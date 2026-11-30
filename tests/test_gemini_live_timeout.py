"""
End-to-end check of the time limits with the real google-genai library,
against a tiny local server that pretends to be Gemini. One fake model
never replies in time; the other answers straight away.
"""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from google import genai
from google.genai import types
from pydantic import BaseModel

from src.ai.gemini_client import GeminiClient, GeminiError


class Hello(BaseModel):
    message: str


class FakeGeminiHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)

        if "slow-model" in self.path:
            time.sleep(3)          # longer than the client's 1 second limit

        body = {
            "candidates": [{
                "content": {"role": "model", "parts": [{"text": json.dumps({"message": "hello"})}]},
                "finishReason": "STOP",
                "index": 0,
            }]
        }
        data = json.dumps(body).encode()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass                   # the client already gave up

    def log_message(self, *args):
        pass


@pytest.fixture
def fake_gemini(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeGeminiHandler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def make_real_client(base_url, models):
    sdk_client = genai.Client(api_key="test-key", http_options=types.HttpOptions(base_url=base_url))
    return GeminiClient("test-key", models=models, client=sdk_client, timeout_seconds=1, total_seconds=20)


def test_slow_model_is_skipped_quickly(fake_gemini):
    client = make_real_client(fake_gemini, ["slow-model", "fast-model"])
    start = time.monotonic()
    reply, model = client.generate_json("Reply in JSON.", "Say hello.", Hello)
    took = time.monotonic() - start

    assert model == "fast-model"
    assert reply == {"message": "hello"}
    assert client.attempts[0] == ("slow-model", "timeout", "no reply within 1s")
    assert took < 2.5        # one 1-second timeout, no second wait on the slow model


def test_only_slow_models_fail_cleanly(fake_gemini):
    client = make_real_client(fake_gemini, ["slow-model"])
    with pytest.raises(GeminiError) as error:
        client.generate_json("Reply in JSON.", "Say hello.", Hello)
    assert error.value.reason == "busy"
