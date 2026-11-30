"""
Built-in feedback used when Gemini isn't available.

It's based only on the skill match and ATS checks, so it's simpler than the
AI feedback, but the app always has something useful to show.
"""

from src.config import get_match_label
from src.core.models import AIFeedback


def _join(items, limit=6):
    """Join names into "A, B and C", or "A, B, C and 2 more" if there are lots."""
    items = list(items)
    if not items:
        return ""

    shown = items[:limit]
    hidden = len(items) - len(shown)

    if hidden > 0:
        return ", ".join(shown) + f" and {hidden} more"
    if len(shown) == 1:
        return shown[0]
    return ", ".join(shown[:-1]) + " and " + shown[-1]


def _summary(match, ats):
    if match.job_skill_count == 0:
        return (
            "We couldn't find skills from our catalogue in this job description, so there's "
            f"no skill score this time. Your resume scores {ats.score}/100 for ATS readiness."
        )

    label = get_match_label(match.score).lower()
    if match.required_total and match.preferred_total:
        text = (
            f"This is a {label}: your resume shows {len(match.required_matched)} of the "
            f"{match.required_total} required skills and {len(match.preferred_matched)} of the "
            f"{match.preferred_total} nice-to-have skills."
        )
    elif match.required_total:
        text = (
            f"This is a {label}: your resume shows {len(match.required_matched)} of the "
            f"{match.required_total} skills this job asks for."
        )
    else:
        text = (
            f"This is a {label}: your resume shows {len(match.preferred_matched)} of the "
            f"{match.preferred_total} nice-to-have skills in this job ad."
        )

    if match.required_missing:
        text += f" The most important gap is {match.required_missing[0]}."
    elif match.preferred_missing:
        text += f" To stand out, add evidence of {match.preferred_missing[0]}."
    else:
        text += " Focus on showing results with numbers to stand out."
    return text


def generate_fallback_feedback(match, ats, notice="", notice_level="info"):
    """Create feedback from the analysis results alone."""
    strengths = []
    if match.required_matched:
        strengths.append(f"You show these required skills: {_join(match.required_matched)}.")
    if match.preferred_matched:
        strengths.append(f"You also have these nice-to-have skills: {_join(match.preferred_matched)}.")
    if match.extra_skills:
        strengths.append(f"Other skills on your resume that could help: {_join(match.extra_skills, limit=5)}.")
    for check in ats.checks:
        if check.status == "pass" and check.key in ("sections", "results"):
            strengths.append(check.detail)
    if not strengths:
        strengths.append("Your resume could be read clearly, which is a good starting point.")

    gaps = []
    if match.required_missing:
        gaps.append(f"Required skills not found in your resume: {_join(match.required_missing)}.")
    if match.preferred_missing:
        gaps.append(f"Nice-to-have skills not found: {_join(match.preferred_missing)}.")
    for check in ats.checks:
        if check.status != "pass" and check.key != "portfolio":
            gaps.append(f"{check.label}: {check.detail}")
    if not gaps:
        gaps.append("No major gaps were found by the keyword scan.")

    keywords = (match.required_missing + match.preferred_missing)[:8]

    learning_plan = []
    for skill in (match.required_missing + match.preferred_missing)[:3]:
        if skill in match.required_missing:
            why = "It's listed as a required skill for this job."
        else:
            why = "It's listed as a nice-to-have, so it can help you stand out."

        if match.skill_categories.get(skill) == "Professional Skills":
            how = (f"Add a resume bullet that shows {skill.lower()} in action, such as a time you "
                   "presented, led or worked with others, and what came of it.")
        else:
            how = f"Build a small project that uses {skill}, then add it to your resume with a clear result."

        learning_plan.append({"skill": skill, "why": why, "how": how})

    next_steps = []
    if match.required_missing:
        next_steps.append(
            "If you already have any of the missing required skills, add them to your resume using the job's exact wording."
        )
    for check in ats.checks:
        if check.status != "pass" and check.tip and len(next_steps) < 3:
            next_steps.append(check.tip)
    if len(next_steps) < 3:
        next_steps.append("Mirror the job's key phrases in your summary and most recent role.")
    if len(next_steps) < 3:
        next_steps.append("Quantify your achievements with numbers wherever you can.")

    return AIFeedback(
        summary=_summary(match, ats),
        strengths=strengths[:5],
        gaps=gaps[:5],
        bullet_rewrites=[],
        keywords_to_add=keywords,
        learning_plan=learning_plan,
        next_steps=next_steps[:3],
        source="offline",
        model="",
        notice=notice,
        notice_level=notice_level,
    )
