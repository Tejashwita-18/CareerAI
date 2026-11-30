"""
Get career feedback from Gemini, falling back to built-in feedback if needed.
"""

from src.ai.fallback_feedback import generate_fallback_feedback
from src.ai.gemini_client import GeminiClient, GeminiError
from src.ai.prompt_builder import SYSTEM_INSTRUCTION, build_feedback_prompt
from src.ai.schemas import CareerFeedbackSchema
from src.core.models import AIFeedback

NO_KEY_NOTICE = (
    "AI feedback is off because no Gemini API key is set, so this is CareerAI's built-in feedback. "
    "Add a free key from Google AI Studio to get personalised AI feedback."
)


def request_gemini_feedback(prompt, api_key, models):
    """
    Ask Gemini for feedback. Returns (feedback_dict, model_name).

    Kept separate so the app can cache successful replies. Raises
    GeminiError on failure (errors are never cached).
    """
    client = GeminiClient(api_key=api_key, models=models)
    return client.generate_json(SYSTEM_INSTRUCTION, prompt, CareerFeedbackSchema)


def _clean_list(items, limit):
    """Drop empty entries and trim the list."""
    cleaned = []
    for item in items or []:
        if isinstance(item, str):
            item = item.strip()
            if item:
                cleaned.append(item)
        elif isinstance(item, dict):
            cleaned.append(item)
    return cleaned[:limit]


def _complete_items(items, required_fields, limit):
    """Keep only dict items where every required field has text."""
    kept = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        complete = True
        for field_name in required_fields:
            value = item.get(field_name)
            if not isinstance(value, str) or not value.strip():
                complete = False
                break
        if complete:
            kept.append(item)
    return kept[:limit]


def feedback_from_dict(data, model):
    """Turn Gemini's JSON reply into an AIFeedback object."""
    return AIFeedback(
        summary=(data.get("summary") or "").strip(),
        strengths=_clean_list(data.get("strengths"), 5),
        gaps=_clean_list(data.get("gaps"), 5),
        bullet_rewrites=_complete_items(data.get("bullet_rewrites"), ["original", "improved"], 3),
        keywords_to_add=_clean_list(data.get("keywords_to_add"), 8),
        learning_plan=_complete_items(data.get("learning_plan"), ["skill", "why", "how"], 4),
        next_steps=_clean_list(data.get("next_steps"), 3),
        source="gemini",
        model=model,
        notice="",
    )


def generate_feedback(resume_text, jd_text, match, ats, api_key, models, request_function=None):
    """
    Return AIFeedback. Never raises: if Gemini can't be used, returns the
    built-in feedback with a notice explaining why.

    `request_function` lets the app pass in a cached version of
    request_gemini_feedback.
    """
    if not api_key:
        return generate_fallback_feedback(match, ats, notice=NO_KEY_NOTICE)

    request_function = request_function or request_gemini_feedback
    prompt = build_feedback_prompt(resume_text, jd_text, match, ats)

    try:
        data, model = request_function(prompt, api_key, tuple(models))
        feedback = feedback_from_dict(data, model)
        if not feedback.summary:
            raise GeminiError("Gemini returned an empty summary.", "bad_response")
        return feedback

    except GeminiError as error:
        notice = error.message + " Showing CareerAI's built-in feedback for now."
        return generate_fallback_feedback(match, ats, notice=notice, notice_level="warning")

    except Exception:
        notice = "Something went wrong while getting AI feedback. Showing CareerAI's built-in feedback for now."
        return generate_fallback_feedback(match, ats, notice=notice, notice_level="warning")
