"""
Build a Markdown report of the analysis that users can download.
"""

from datetime import date

from src.config import APP_NAME, get_match_label

STATUS_ICONS = {"pass": "✅", "warn": "⚠️", "fail": "❌"}


def _bullets(items):
    if not items:
        return "- None\n"
    lines = ""
    for item in items:
        lines += f"- {item}\n"
    return lines


def build_markdown_report(result):
    """Return the whole report as a Markdown string."""
    match = result.match
    ats = result.ats
    feedback = result.feedback

    lines = []
    lines.append(f"# {APP_NAME} resume report")
    lines.append(f"_Generated {date.today().strftime('%d %B %Y')}_\n")

    lines.append("## Scores\n")
    if match.job_skill_count:
        lines.append(f"- **Skill match:** {match.score}% ({get_match_label(match.score)})")
        lines.append(f"  - Required skills: {len(match.required_matched)} of {match.required_total}")
        if match.preferred_total:
            lines.append(f"  - Nice-to-have skills: {len(match.preferred_matched)} of {match.preferred_total}")
    else:
        lines.append("- **Skill match:** not available (no known skills found in the job description)")
    lines.append(f"- **ATS readiness:** {ats.score}/100\n")

    lines.append("## Skills\n")
    lines.append("**Required, found:** " + (", ".join(match.required_matched) or "none"))
    lines.append("\n**Required, missing:** " + (", ".join(match.required_missing) or "none"))
    if match.preferred_total:
        lines.append("\n**Nice to have, found:** " + (", ".join(match.preferred_matched) or "none"))
        lines.append("\n**Nice to have, missing:** " + (", ".join(match.preferred_missing) or "none"))
    if match.extra_skills:
        lines.append("\n**Other skills on your resume:** " + ", ".join(match.extra_skills))
    lines.append("")

    lines.append("## ATS checklist\n")
    for check in ats.checks:
        icon = STATUS_ICONS.get(check.status, "")
        lines.append(f"- {icon} **{check.label}** ({check.points}/{check.max_points}): {check.detail}")
        if check.tip:
            lines.append(f"  - Tip: {check.tip}")
    lines.append("")

    if feedback:
        source = f"Gemini ({feedback.model})" if feedback.source == "gemini" else "CareerAI built-in feedback"
        lines.append(f"## Feedback\n_Source: {source}_\n")
        lines.append(feedback.summary + "\n")

        lines.append("### Strengths\n")
        lines.append(_bullets(feedback.strengths))

        lines.append("### Gaps\n")
        lines.append(_bullets(feedback.gaps))

        if feedback.bullet_rewrites:
            lines.append("### Suggested bullet rewrites\n")
            for rewrite in feedback.bullet_rewrites:
                lines.append(f"- **Before:** {rewrite.get('original', '')}")
                lines.append(f"  **After:** {rewrite.get('improved', '')}")
            lines.append("")

        if feedback.keywords_to_add:
            lines.append("### Keywords to add (if they're true for you)\n")
            lines.append(", ".join(feedback.keywords_to_add) + "\n")

        if feedback.learning_plan:
            lines.append("### Learning plan\n")
            for step in feedback.learning_plan:
                lines.append(f"- **{step.get('skill', '')}**: {step.get('why', '')} {step.get('how', '')}")
            lines.append("")

        lines.append("### Next steps\n")
        lines.append(_bullets(feedback.next_steps))

    return "\n".join(lines)
