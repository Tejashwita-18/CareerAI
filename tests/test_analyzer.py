from pathlib import Path

from src.core.analyzer import analyze
from src.core.report import build_markdown_report
from src.parsers.jd_parser import parse_jd_file
from src.parsers.resume_parser import parse_resume
from tests.test_gemini_client import GOOD_REPLY

SAMPLES = Path(__file__).resolve().parent.parent / "assets" / "samples"


def load_samples():
    resume = parse_resume("sample_resume.pdf", (SAMPLES / "sample_resume.pdf").read_bytes())
    job = parse_jd_file("sample_job.txt", (SAMPLES / "sample_job.txt").read_bytes())
    return resume, job


def test_sample_analysis_without_ai():
    resume, job = load_samples()
    result = analyze(resume, job)

    match = result.match
    assert "SQL" in match.required_matched
    assert "Power BI" in match.required_missing          # used daily in the job, so still required
    assert "Mentoring" not in match.required_missing     # only mentioned under "What we offer"
    assert "AWS" in match.preferred_missing
    assert 0 <= match.score <= 100
    assert result.ats.score >= 80
    assert result.feedback.source == "offline"


def test_sample_analysis_with_ai():
    resume, job = load_samples()
    result = analyze(resume, job, api_key="key", models=["m"], request_function=lambda p, k, m: (GOOD_REPLY, "m"))
    assert result.feedback.source == "gemini"


def test_report_contains_every_section():
    resume, job = load_samples()
    report = build_markdown_report(analyze(resume, job))
    for heading in ["# CareerAI resume report", "## Scores", "## Skills", "## ATS checklist", "## Feedback", "### Next steps"]:
        assert heading in report
