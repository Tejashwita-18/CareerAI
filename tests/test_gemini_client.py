import json
from types import SimpleNamespace

import httpx
import pytest
from google.genai import errors

from src.ai.gemini_client import GeminiClient, GeminiError, classify_error
from src.ai.schemas import CareerFeedbackSchema

GOOD_REPLY = {
    "summary": "A solid fit.",
    "strengths": ["Strong SQL"],
    "gaps": ["No Power BI"],
    "bullet_rewrites": [{"original": "Did reports", "improved": "Built weekly SQL reports for 12 managers"}],
    "keywords_to_add": ["Power BI"],
    "learning_plan": [{"skill": "Power BI", "why": "Used daily", "how": "Rebuild a Tableau dashboard in Power BI"}],
    "next_steps": ["Add Power BI to your skills if you've used it"],
}


def busy():
    return errors.ServerError(503, {"error": {"code": 503, "message": "The model is overloaded.", "status": "UNAVAILABLE"}})


def quota():
    return errors.ClientError(429, {"error": {"code": 429, "message": "Quota exceeded.", "status": "RESOURCE_EXHAUSTED"}})


def bad_key():
    return errors.ClientError(400, {"error": {"code": 400, "message": "API key not valid.", "status": "INVALID_ARGUMENT"}})


def missing_model():
    return errors.ClientError(404, {"error": {"code": 404, "message": "models/x is not found.", "status": "NOT_FOUND"}})


class FakeModels:
    """Plays back a script of replies/errors and records which models were called."""

    def __init__(self, script):
        self.script = list(script)
        self.calls = []

    def generate_content(self, model, contents, config):
        self.calls.append(model)
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step


def make_client(script, models=("model-a", "model-b")):
    fake_models = FakeModels(script)
    waits = []
    client = GeminiClient(
        api_key="test-key",
        models=list(models),
        client=SimpleNamespace(models=fake_models),
        sleep=waits.append,
    )
    return client, fake_models, waits


def text_reply(data):
    return SimpleNamespace(parsed=None, text=json.dumps(data))


def ask(client):
    return client.generate_json("system", "prompt", CareerFeedbackSchema)


def test_success_on_first_try():
    client, fake, waits = make_client([text_reply(GOOD_REPLY)])
    reply, model = ask(client)
    assert reply["summary"] == "A solid fit."
    assert model == "model-a"
    assert waits == []


def test_parsed_pydantic_reply_is_used():
    parsed = CareerFeedbackSchema.model_validate(GOOD_REPLY)
    client, fake, waits = make_client([SimpleNamespace(parsed=parsed, text="")])
    reply, model = ask(client)
    assert reply["strengths"] == ["Strong SQL"]


def test_busy_model_is_retried_after_a_wait():
    client, fake, waits = make_client([busy(), text_reply(GOOD_REPLY)])
    reply, model = ask(client)
    assert fake.calls == ["model-a", "model-a"]
    assert waits == [2]
    assert model == "model-a"


def test_quota_moves_to_next_model_without_waiting():
    client, fake, waits = make_client([quota(), text_reply(GOOD_REPLY)])
    reply, model = ask(client)
    assert fake.calls == ["model-a", "model-b"]
    assert model == "model-b"
    assert waits == []


def test_still_busy_moves_to_next_model():
    client, fake, waits = make_client([busy(), busy(), text_reply(GOOD_REPLY)])
    reply, model = ask(client)
    assert fake.calls == ["model-a", "model-a", "model-b"]
    assert model == "model-b"


def test_missing_model_moves_to_next_model():
    client, fake, waits = make_client([missing_model(), text_reply(GOOD_REPLY)])
    assert ask(client)[1] == "model-b"


def test_invalid_reply_moves_to_next_model():
    client, fake, waits = make_client([SimpleNamespace(parsed=None, text="not json"), text_reply(GOOD_REPLY)])
    assert ask(client)[1] == "model-b"


def test_network_error_is_retried():
    client, fake, waits = make_client([httpx.ConnectError("down"), text_reply(GOOD_REPLY)])
    assert ask(client)[1] == "model-a"
    assert waits == [2]


def test_bad_api_key_stops_immediately():
    client, fake, waits = make_client([bad_key(), text_reply(GOOD_REPLY)])
    with pytest.raises(GeminiError) as error:
        ask(client)
    assert error.value.reason == "invalid_key"
    assert fake.calls == ["model-a"]


def test_everything_busy_gives_honest_message():
    client, fake, waits = make_client([busy(), busy(), busy(), busy()])
    with pytest.raises(GeminiError) as error:
        ask(client)
    assert error.value.reason == "busy"
    assert "busy" in error.value.message


def test_all_quota_used_gives_quota_message():
    client, fake, waits = make_client([quota(), quota()])
    with pytest.raises(GeminiError) as error:
        ask(client)
    assert error.value.reason == "quota"


def test_gives_up_after_total_time_limit():
    times = iter([0, 0, 200, 200, 200])
    fake_models = FakeModels([busy(), busy(), busy()])
    client = GeminiClient("key", models=["a", "b"], client=SimpleNamespace(models=fake_models),
                          sleep=lambda seconds: None, clock=lambda: next(times))
    with pytest.raises(GeminiError) as error:
        ask(client)
    assert error.value.reason == "busy"
    assert len(fake_models.calls) == 1


def test_no_api_key():
    with pytest.raises(GeminiError) as error:
        GeminiClient(api_key="")
    assert error.value.reason == "no_key"


def test_classify_error():
    assert classify_error(busy()) == "busy"
    assert classify_error(quota()) == "quota"
    assert classify_error(bad_key()) == "invalid_key"
    assert classify_error(missing_model()) == "model_unavailable"


def test_attempts_are_recorded():
    client, fake, waits = make_client([quota(), text_reply(GOOD_REPLY)])
    ask(client)
    assert client.attempts[0][0] == "model-a"
    assert client.attempts[0][1] == "quota"
    assert "429" in client.attempts[0][2]
    assert client.attempts[1] == ("model-b", "ok", "")


# ---------------- Timeouts (a model that never replies) ----------------

def test_timeout_moves_to_next_model_without_retrying():
    client, fake, waits = make_client([httpx.ReadTimeout("no reply"), text_reply(GOOD_REPLY)])
    reply, model = ask(client)
    assert fake.calls == ["model-a", "model-b"]
    assert model == "model-b"
    assert waits == []
    assert client.attempts[0][1] == "timeout"


def test_all_models_timing_out_gives_busy_message():
    client, fake, waits = make_client([httpx.ReadTimeout("x"), httpx.ReadTimeout("x")])
    with pytest.raises(GeminiError) as error:
        ask(client)
    assert error.value.reason == "busy"
    assert "slow" in error.value.message


class RecordingModels(FakeModels):
    """Also records the time limit given to each request."""

    def __init__(self, script):
        super().__init__(script)
        self.timeouts = []

    def generate_content(self, model, contents, config):
        self.timeouts.append(config.http_options.timeout)
        return super().generate_content(model, contents, config)


def test_request_time_limit_never_passes_total_limit():
    # 70 seconds have already gone when the second model is tried.
    times = iter([0, 0, 70])
    fake_models = RecordingModels([httpx.ReadTimeout("x"), text_reply(GOOD_REPLY)])
    client = GeminiClient("key", models=["a", "b"], client=SimpleNamespace(models=fake_models),
                          clock=lambda: next(times), timeout_seconds=30, total_seconds=80)
    ask(client)
    assert fake_models.timeouts == [30000, 10000]    # milliseconds


def test_progress_messages():
    messages = []
    fake_models = FakeModels([text_reply(GOOD_REPLY)])
    client = GeminiClient("key", models=["a"], client=SimpleNamespace(models=fake_models), log=messages.append)
    ask(client)
    assert messages[0].startswith("Trying a (attempt 1")


def deadline_exceeded():
    return errors.ServerError(504, {"error": {"code": 504, "message": "Deadline expired before operation could complete.",
                                              "status": "DEADLINE_EXCEEDED"}})


def test_deadline_exceeded_moves_on_without_retrying():
    # This is what gemini-3.8-flash returned in real use when it was overloaded.
    client, fake, waits = make_client([deadline_exceeded(), text_reply(GOOD_REPLY)])
    reply, model = ask(client)
    assert fake.calls == ["model-a", "model-b"]
    assert waits == []
    assert client.attempts[0][1] == "timeout"


def test_only_deadline_errors_give_busy_message():
    client, fake, waits = make_client([deadline_exceeded(), deadline_exceeded()])
    with pytest.raises(GeminiError) as error:
        ask(client)
    assert error.value.reason == "busy"
    assert classify_error(deadline_exceeded()) == "timeout"
