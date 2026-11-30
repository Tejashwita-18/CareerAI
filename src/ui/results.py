"""
The results section: scores, summary and the four detail tabs.
"""

import streamlit as st

from src.config import MATCH_BANDS, PREFERRED_SKILL_WEIGHT, get_match_label
from src.core.report import build_markdown_report
from src.ui.components import badge, chip, chips, esc, point_list, show, strip

CHECK_ICONS = {"pass": "✓", "warn": "!", "fail": "✕"}
CHECK_STATUS_WORDS = {"pass": "Passed", "warn": "Could be better", "fail": "Needs fixing"}


def _band_tone(score):
    """Badge colour for a match score."""
    if score >= MATCH_BANDS[1][0]:      # Good or Strong
        return "good"
    if score >= MATCH_BANDS[2][0]:      # Partial
        return "warn"
    return "bad"


# ----------------------------------------------------------------------
# Score panels
# ----------------------------------------------------------------------

def _skill_panel(match):
    if match.job_skill_count == 0:
        return f"""
<div class="score-panel">
  <div class="score-head"><span class="score-title">Skill match</span>{badge("No score", "neutral")}</div>
  <div class="score-figure">–</div>
  <p class="score-note">
    None of the skills CareerAI knows were found in this job ad, so there's no score.
    The feedback below still looks at the whole ad.
  </p>
</div>"""

    parts = []
    for skill in match.required_matched:
        parts.append(("found", 2, f"{skill}: required, on your resume"))
    for skill in match.required_missing:
        parts.append(("missing", 2, f"{skill}: required, missing"))
    for skill in match.preferred_matched:
        parts.append(("found", 1, f"{skill}: nice to have, on your resume"))
    for skill in match.preferred_missing:
        parts.append(("missing", 1, f"{skill}: nice to have, missing"))

    found_count = len(match.all_matched)
    missing_count = len(match.all_missing)
    bar_label = f"{found_count} of {match.job_skill_count} job skills found on your resume"

    found_parts = []
    missing_parts = []
    if match.required_total:
        found_parts.append(f"{len(match.required_matched)} of {match.required_total} required")
        missing_parts.append(f"{len(match.required_missing)} required")
    if match.preferred_total:
        found_parts.append(f"{len(match.preferred_matched)} of {match.preferred_total} nice-to-have")
        missing_parts.append(f"{len(match.preferred_missing)} nice-to-have")
    found_text = "Found " + " and ".join(found_parts)
    missing_text = "Missing " + " and ".join(missing_parts)

    lines = f'<li><span class="dot found"></span>{found_text}</li>'
    if missing_count:
        lines += f'<li><span class="dot missing"></span>{missing_text}</li>'

    if match.preferred_total and match.required_total:
        weight_text = "half" if PREFERRED_SKILL_WEIGHT == 0.5 else f"{PREFERRED_SKILL_WEIGHT:g}×"
        note = (f"Required skills (long segments) count fully and nice-to-have skills "
                f"(short segments) count {weight_text}. Hover over the bar to see each skill.")
    else:
        note = "Each segment is one skill from the job ad. Hover over the bar to see which."
    label = get_match_label(match.score)

    return f"""
<div class="score-panel">
  <div class="score-head"><span class="score-title">Skill match</span>{badge(label, _band_tone(match.score))}</div>
  <div class="score-figure">{match.score}<span class="unit">%</span></div>
  {strip(parts, bar_label)}
  <ul class="score-lines">{lines}</ul>
  <p class="score-note">{note}</p>
</div>"""


def _ats_panel(ats):
    parts = []
    counts = {"pass": 0, "warn": 0, "fail": 0}
    for check in ats.checks:
        kind = {"pass": "found", "warn": "warn", "fail": "missing"}[check.status]
        parts.append((kind, check.max_points, f"{check.label}: {check.points}/{check.max_points}"))
        counts[check.status] += 1

    if ats.score >= 80:
        tone, label = "good", "Ready"
    elif ats.score >= 60:
        tone, label = "warn", "Nearly there"
    else:
        tone, label = "bad", "Needs work"

    lines = f'<li><span class="dot found"></span>{counts["pass"]} of {len(ats.checks)} checks passed</li>'
    if counts["warn"]:
        lines += f'<li><span class="dot warn"></span>{counts["warn"]} could be better</li>'
    if counts["fail"]:
        lines += f'<li><span class="dot missing"></span>{counts["fail"]} need fixing</li>'

    return f"""
<div class="score-panel">
  <div class="score-head"><span class="score-title">ATS readiness</span>{badge(label, tone)}</div>
  <div class="score-figure">{ats.score}<span class="unit">/100</span></div>
  {strip(parts, f"{counts['pass']} of {len(ats.checks)} ATS checks passed")}
  <ul class="score-lines">{lines}</ul>
  <p class="score-note">How easily applicant tracking software and recruiters can read your resume.
  See the ATS check tab for details.</p>
</div>"""


# ----------------------------------------------------------------------
# Summary
# ----------------------------------------------------------------------

def _summary(feedback):
    if feedback.source == "gemini":
        source = f"AI feedback from Google Gemini ({esc(feedback.model)}). Check it before acting on it."
    else:
        source = "Built-in feedback based on the skill match and ATS check."

    notice = ""
    if feedback.notice:
        level = "info" if feedback.notice_level == "info" else "warning"
        icon = "i" if level == "info" else "!"
        notice = (
            f'<div class="notice {level}" role="status">'
            f'<span class="icon" aria-hidden="true">{icon}</span><span>{esc(feedback.notice)}</span></div>'
        )

    return f"""
{notice}
<div class="summary-box">
  <p>{esc(feedback.summary)}</p>
  <p class="summary-source">{source}</p>
</div>"""


# ----------------------------------------------------------------------
# Tabs
# ----------------------------------------------------------------------

def _overview_tab(feedback):
    left, right = st.columns(2, gap="large")
    with left:
        show('<p class="section-title">Strengths</p>' + point_list(feedback.strengths, "found"))
    with right:
        show('<p class="section-title">Gaps</p>' + point_list(feedback.gaps, "missing"))
    show(
        '<p class="section-title">Next steps</p>'
        '<p class="section-help">Most important first.</p>'
        + point_list(feedback.next_steps, "step")
    )


def _skill_note(skill, match):
    if skill in match.implied_by:
        return f"via {match.implied_by[skill]}"
    return ""


def _skills_tab(match):
    if match.job_skill_count == 0:
        show('<p class="empty-note tab-intro">No known skills were found in this job ad.</p>')

    required = []
    for skill in match.required_matched:
        required.append(chip(skill, "found", note=_skill_note(skill, match)))
    for skill in match.required_missing:
        required.append(chip(skill, "missing"))

    preferred = []
    for skill in match.preferred_matched:
        preferred.append(chip(skill, "found", note=_skill_note(skill, match), soft=True))
    for skill in match.preferred_missing:
        preferred.append(chip(skill, "missing", soft=True))

    extra = []
    for skill in match.extra_skills:
        extra.append(chip(skill, "neutral"))

    markup = '<p class="section-title">Required by the job</p>'
    markup += chips(required, "The job ad doesn't list required skills that CareerAI knows.")

    markup += '<p class="section-title">Nice to have</p>'
    markup += chips(preferred, "No nice-to-have skills were listed.")

    notes = []
    for skill, source in match.implied_by.items():
        notes.append(f"{esc(skill)} is counted because your resume mentions {esc(source)}.")
    for skill, source in match.covered_by.items():
        notes.append(f"{esc(skill)} isn't counted: the job accepts {esc(source)} instead, and you have it.")
    for note in notes:
        markup += f'<p class="skill-note">{note}</p>'

    markup += '<p class="section-title">Other skills on your resume</p>'
    markup += '<p class="section-help">Not mentioned in this job ad, but they may still be worth keeping.</p>'
    markup += chips(extra, "None found.")
    show(markup)


def _ats_tab(ats):
    rows = ""
    for check in ats.checks:
        icon = CHECK_ICONS[check.status]
        tip = f'<p class="check-tip">{esc(check.tip)}</p>' if check.tip else ""
        rows += f"""
<div class="check-row">
  <span class="check-icon {check.status}" aria-hidden="true">{icon}</span>
  <span class="check-label">{esc(check.label)}<span class="sr-only"> ({CHECK_STATUS_WORDS[check.status]})</span></span>
  <span class="check-points">{check.points}/{check.max_points}</span>
  <p class="check-detail">{esc(check.detail)}</p>
  {tip}
</div>"""
    show(
        '<p class="section-help tab-intro">'
        "These checks look at the plain text an applicant tracking system reads. Points add up to 100.</p>"
        + rows
    )


def _improve_tab(feedback, match):
    markup = '<p class="section-title">Stronger resume bullets</p>'
    if feedback.bullet_rewrites:
        markup += '<p class="section-help">Rewritten to match this job. Replace anything in [brackets] with your real numbers.</p>'
        for rewrite in feedback.bullet_rewrites:
            markup += f"""
<div class="rewrite">
  <div class="before"><span class="tag">Now</span>{esc(rewrite.get("original", ""))}</div>
  <div class="after"><span class="tag">Suggested</span>{esc(rewrite.get("improved", ""))}</div>
</div>"""
    else:
        markup += '<p class="empty-note">Bullet rewrites come from the AI feedback. Add a Gemini API key to see them.</p>'

    markup += '<p class="section-title">Keywords to add</p>'
    markup += '<p class="section-help">Only add the ones that are true for you, using the job\'s wording.</p>'
    keyword_chips = []
    for keyword in feedback.keywords_to_add:
        keyword_chips.append(chip(keyword, "missing", soft=True))
    markup += chips(keyword_chips, "No missing keywords found.")

    markup += '<p class="section-title">What to learn next</p>'
    if feedback.learning_plan:
        markup += '<p class="section-help">Most useful for this job first.</p>'
        for step in feedback.learning_plan:
            markup += f"""
<div class="plan-item">
  <span class="plan-skill">{esc(step.get("skill", ""))}</span>
  <p class="why">{esc(step.get("why", ""))}</p>
  <p>{esc(step.get("how", ""))}</p>
</div>"""
    else:
        markup += '<p class="empty-note">Nothing urgent. You already cover the skills this job asks for.</p>'
    show(markup)


# ----------------------------------------------------------------------
# Whole section
# ----------------------------------------------------------------------

def render_results(result, resume_label, job_label):
    """Show everything for one analysis."""
    with st.container(key="results"):
        show('<hr class="results-rule">')
        head_left, head_right = st.columns([0.72, 0.28], vertical_alignment="bottom")
        with head_left:
            show(f"""
<h2 class="results-title">Your results</h2>
<p class="results-meta"><b>{esc(resume_label)}</b> compared with <b>{esc(job_label)}</b></p>
""")
        with head_right:
            st.download_button(
                "Download report",
                data=build_markdown_report(result),
                file_name="careerai-report.md",
                mime="text/markdown",
                icon=":material/download:",
                on_click="ignore",
                width="stretch",
            )

        st.space("small")
        left, right = st.columns(2, gap="medium")
        with left:
            show(_skill_panel(result.match))
        with right:
            show(_ats_panel(result.ats))

        show(_summary(result.feedback))

        overview, skills, ats_tab, improve = st.tabs(["Overview", "Skills", "ATS check", "Improve"])
        with overview:
            _overview_tab(result.feedback)
        with skills:
            _skills_tab(result.match)
        with ats_tab:
            _ats_tab(result.ats)
        with improve:
            _improve_tab(result.feedback, result.match)
