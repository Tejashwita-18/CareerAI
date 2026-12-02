"""
The full analysis pipeline, kept separate from the user interface so it can
be tested on its own.
"""

from src.ai.feedback_generator import generate_feedback
from src.analysis.ats_checker import check_resume
from src.analysis.scorer import match_skills
from src.core.models import AnalysisResult


def analyze(resume, job, api_key="", models=None, request_function=None):
    """
    Analyse a resume against a job description.

    resume and job are DocumentText objects (see parsers). Returns an
    AnalysisResult with the skill match, ATS checks and feedback.
    """
    match = match_skills(resume.text, job.text)
    ats = check_resume(resume.text, resume.links)

    feedback = generate_feedback(
        resume_text=resume.text,
        jd_text=job.text,
        match=match,
        ats=ats,
        api_key=api_key,
        models=models or [],
        request_function=request_function,
    )

    return AnalysisResult(
        match=match,
        ats=ats,
        resume_word_count=resume.word_count,
        jd_word_count=job.word_count,
        jd_source=job.source,
        feedback=feedback,
        jd_text=job.text,
    )
