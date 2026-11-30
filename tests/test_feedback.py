from src.ai.fallback_feedback import generate_fallback_feedback
from src.ai.feedback_generator import NO_KEY_NOTICE, generate_feedback
from src.ai.gemini_client import GeminiError
from src.ai.prompt_builder import build_feedback_prompt
from src.analysis.ats_checker import check_resume
from src.analysis.scorer import match_skills
from tests.test_gemini_client import GOOD_REPLY

RESUME = "Jordan Lee\njordan@example.com\nExperience\nBuilt Tableau dashboards with SQL and Python.\nSkills\nPython, SQL"
JOB = "Requirements:\n- Python\n- SQL\n- Power BI\nNice to have:\n- AWS"


def make_inputs():
    return match_skills(RESUME, JOB), check_resume(RESUME)


def test_no_key_uses_built_in_feedback():
    match, ats = make_inputs()
    feedback = generate_feedback(RESUME, JOB, match, ats, api_key="", models=[])
    assert feedback.source == "offline"
    assert feedback.notice == NO_KEY_NOTICE
    assert "Power BI" in feedback.summary


def test_gemini_success():
    match, ats = make_inputs()

    def fake_request(prompt, api_key, models):
        assert "<resume>" in prompt and "<job_description>" in prompt
        return GOOD_REPLY, "gemini-3.8-flash"

    feedback = generate_feedback(RESUME, JOB, match, ats, "key", ["gemini-3.8-flash"], request_function=fake_request)
    assert feedback.source == "gemini"
    assert feedback.model == "gemini-3.8-flash"
    assert feedback.bullet_rewrites[0]["improved"].startswith("Built weekly")
    assert feedback.notice == ""


def test_gemini_error_falls_back_with_the_real_reason():
    match, ats = make_inputs()

    def fake_request(prompt, api_key, models):
        raise GeminiError("Gemini rejected the API key.", "invalid_key")

    feedback = generate_feedback(RESUME, JOB, match, ats, "bad", [], request_function=fake_request)
    assert feedback.source == "offline"
    assert feedback.notice.startswith("Gemini rejected the API key.")


def test_unexpected_error_never_crashes():
    match, ats = make_inputs()

    def fake_request(prompt, api_key, models):
        raise RuntimeError("boom")

    feedback = generate_feedback(RESUME, JOB, match, ats, "key", [], request_function=fake_request)
    assert feedback.source == "offline"
    assert feedback.summary


def test_empty_gemini_reply_falls_back():
    match, ats = make_inputs()
    empty = dict(GOOD_REPLY, summary="  ")
    feedback = generate_feedback(RESUME, JOB, match, ats, "key", [], request_function=lambda p, k, m: (empty, "m"))
    assert feedback.source == "offline"


def test_fallback_feedback_content():
    match, ats = make_inputs()
    feedback = generate_fallback_feedback(match, ats)
    assert feedback.summary
    assert 1 <= len(feedback.strengths) <= 5
    assert 1 <= len(feedback.gaps) <= 5
    assert len(feedback.next_steps) <= 3
    assert feedback.keywords_to_add == ["Power BI", "AWS"]
    assert feedback.learning_plan[0]["skill"] == "Power BI"


def test_fallback_when_job_has_no_known_skills():
    match = match_skills(RESUME, "Friendly barista wanted for a busy cafe in the city centre.")
    feedback = generate_fallback_feedback(match, check_resume(RESUME))
    assert "no skill score" in feedback.summary


def test_prompt_has_labelled_sections():
    match, ats = make_inputs()
    prompt = build_feedback_prompt(RESUME, JOB, match, ats)
    for tag in ["<job_description>", "</job_description>", "<resume>", "</resume>", "<keyword_scan>"]:
        assert tag in prompt
    assert "Required skills missing: Power BI" in prompt


def test_incomplete_ai_items_are_dropped():
    match, ats = make_inputs()
    reply = dict(GOOD_REPLY)
    reply["bullet_rewrites"] = [{"original": "", "improved": "Something"}, {"original": "Did X", "improved": "Did X well"}]
    reply["learning_plan"] = [{"skill": "AWS", "why": "", "how": "Course"}]
    feedback = generate_feedback(RESUME, JOB, match, ats, "key", [], request_function=lambda p, k, m: (reply, "m"))
    assert feedback.bullet_rewrites == [{"original": "Did X", "improved": "Did X well"}]
    assert feedback.learning_plan == []


def test_fallback_summary_with_only_nice_to_have_skills():
    match = match_skills(RESUME, "Nice to have: AWS, Python\nWe're a friendly team in Sydney looking for a graduate.")
    feedback = generate_fallback_feedback(match, check_resume(RESUME))
    assert "0 of the 0" not in feedback.summary
    assert "nice-to-have" in feedback.summary
