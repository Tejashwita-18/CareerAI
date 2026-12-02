"""
The results dashboard:

1. four score cards (match score, must-haves, nice-to-haves, ATS)
2. two charts (skills by area, ATS breakdown)
3. the AI summary and the next steps
4. a details panel with tabs (skills table, rewrites, learning plan,
   ATS checks and the highlighted job ad)

Before the first analysis, render_welcome() shows the same layout empty.
"""

import streamlit as st

from src.config import PREFERRED_SKILL_WEIGHT, get_match_label
from src.core.report import build_markdown_report
from src.ui.charts import ats_breakdown, donut, progress_bar, skills_by_area
from src.ui.components import badge, chips, empty_note, esc, icon, item_list, section_title, show
from src.ui.markup import mark_up_job_ad
from src.ui.upload_section import CHECK_BUTTON, SAMPLE_BUTTON

DETAIL_TABS = ["Skills", "Bullet rewrites", "Learning plan", "ATS checks", "Job ad"]


def _names(items, limit=3):
    """'A, B and C', or 'A, B, C and 2 more'."""
    shown = items[:limit]
    hidden = len(items) - len(shown)
    if hidden > 0:
        return ", ".join(shown) + f" and {hidden} more"
    if len(shown) == 1:
        return shown[0]
    return ", ".join(shown[:-1]) + " and " + shown[-1]


def _weight_text():
    if PREFERRED_SKILL_WEIGHT == 0.5:
        return "half"
    return f"{PREFERRED_SKILL_WEIGHT:g} times"


def _panel(title, help_text, body, extra_class=""):
    """A white dashboard panel with a heading."""
    help_html = f"<p>{esc(help_text)}</p>" if help_text else ""
    return f"""
<section class="panel {extra_class}">
  <div class="panel-head"><h3>{esc(title)}</h3>{help_html}</div>
  {body}
</section>"""


# ----------------------------------------------------------------------
# 1. Score cards
# ----------------------------------------------------------------------

def _score_note(match):
    if not match.job_skill_count:
        return "CareerAI didn't find any skills it knows in this ad. Try pasting the full ad text."
    if match.required_missing:
        return f"Missing must-haves: {esc(_names(match.required_missing))}."
    if match.preferred_missing:
        return f"You have every must-have. Missing nice-to-haves: {esc(_names(match.preferred_missing))}."
    return "Your resume shows every skill this ad asks for."


def _hero_card(score, verdict, note):
    return f"""
<div class="kpi hero">
  <div class="hero-text">
    <p class="kpi-label">Match score</p>
    <p class="hero-verdict">{esc(verdict)}</p>
    <p class="hero-note">{note}</p>
  </div>
  {donut(score, "Match score" if score is None else f"Match score {score} percent")}
</div>"""


def _kpi_card(colour, icon_name, label, value, unit, bar, note):
    return f"""
<div class="kpi">
  <div class="kpi-top">{icon(icon_name, colour)}<p class="kpi-label">{esc(label)}</p></div>
  <p class="kpi-value">{value}<span class="unit">{unit}</span></p>
  {bar}
  <p class="kpi-note">{note}</p>
</div>"""


def _kpi_row(match, ats):
    if match.job_skill_count:
        hero = _hero_card(match.score, get_match_label(match.score), _score_note(match))
    else:
        hero = _hero_card(None, "No score yet", _score_note(match))

    found, total = len(match.required_matched), match.required_total
    if total:
        missing = len(match.required_missing)
        must = _kpi_card("teal", "task_alt", "Must-have skills", found, f"/{total}",
                         progress_bar(found, total, "teal"),
                         "All found" if missing == 0 else f"{missing} missing")
    else:
        must = _kpi_card("teal", "task_alt", "Must-have skills", "None", "", "", "The ad doesn't list any")

    found, total = len(match.preferred_matched), match.preferred_total
    if total:
        nice = _kpi_card("orange", "star", "Nice-to-have skills", found, f"/{total}",
                         progress_bar(found, total, "orange"), f"Count {_weight_text()} as much")
    else:
        nice = _kpi_card("orange", "star", "Nice-to-have skills", "None", "", "", "The ad doesn't list any")

    passed = sum(1 for check in ats.checks if check.status == "pass")
    ats_card = _kpi_card("violet", "fact_check", "ATS score", ats.score, "/100",
                         progress_bar(ats.score, 100, "violet"),
                         f"{passed} of {len(ats.checks)} checks passed")

    return f'<div class="kpi-grid">{hero}{must}{nice}{ats_card}</div>'


# ----------------------------------------------------------------------
# 2. Charts and 3. feedback
# ----------------------------------------------------------------------

def _charts_row(match, ats):
    skills_panel = _panel(
        "Skills by area",
        "Every skill the job ad asks for, grouped by area. Hover over a bar to see the skills.",
        skills_by_area(match),
        "wide",
    )
    ats_panel = _panel(
        "ATS breakdown",
        f"Points for each check. Total: {ats.score} out of 100.",
        ats_breakdown(ats),
    )
    return f'<div class="panel-grid">{skills_panel}{ats_panel}</div>'


def _feedback_row(feedback):
    if feedback.source == "gemini":
        source = f'<span class="source-tag ai">{icon("auto_awesome")}Google Gemini</span>'
    else:
        source = '<span class="source-tag">Built-in feedback</span>'

    notice = ""
    if feedback.notice:
        level = "info" if feedback.notice_level == "info" else "warning"
        notice = f'<div class="notice {level}" role="status">{esc(feedback.notice)}</div>'

    summary_body = f"""
{notice}
<p class="lead">{esc(feedback.summary)}</p>
<div class="two-lists">
  <div><h4>Strengths</h4>{item_list(feedback.strengths, "good")}</div>
  <div><h4>Gaps</h4>{item_list(feedback.gaps, "gap")}</div>
</div>"""
    summary_panel = f"""
<section class="panel wide">
  <div class="panel-head row"><div><h3>Summary</h3><p>Check AI feedback before acting on it.</p></div>{source}</div>
  {summary_body}
</section>"""

    steps_body = (
        item_list(feedback.next_steps, "steps")
        + '<h4 class="sub-head">Keywords to add</h4>'
        + chips(feedback.keywords_to_add, "Nothing missing that CareerAI could find.")
    )
    steps_panel = _panel("Next steps", "Most important first.", steps_body)
    return f'<div class="panel-grid">{summary_panel}{steps_panel}</div>'


# ----------------------------------------------------------------------
# 4. Details tabs
# ----------------------------------------------------------------------

def _skill_rows(match):
    """Table rows, most useful first: missing must-haves at the top."""
    rows = []
    for skill in match.required_missing:
        rows.append((skill, "Must-have", "missing", ""))
    for skill in match.required_matched:
        rows.append((skill, "Must-have", "found", match.implied_by.get(skill, "")))
    for skill in match.preferred_missing:
        rows.append((skill, "Nice to have", "missing soft", ""))
    for skill in match.preferred_matched:
        rows.append((skill, "Nice to have", "found", match.implied_by.get(skill, "")))

    html_rows = ""
    for skill, priority, status, via in rows:
        note = f'<span class="cell-note">Counted because your resume mentions {esc(via)}</span>' if via else ""
        html_rows += (
            f'<tr><td><span class="cell-main">{esc(skill)}</span>{note}</td>'
            f"<td>{priority}</td><td>{badge(status)}</td></tr>"
        )

    for skill, used in match.covered_by.items():
        note = f'<span class="cell-note">The job accepts {esc(used)} instead, and you have it</span>'
        html_rows += (
            f'<tr><td><span class="cell-main">{esc(skill)}</span>{note}</td>'
            f"<td>Either/or</td><td>{badge('covered')}</td></tr>"
        )
    return html_rows


def _skills_tab(match):
    markup = section_title(
        "Skills in the job ad",
        "Missing must-haves are listed first, because adding them raises your score the most.",
        first=True,
    )
    rows = _skill_rows(match)
    if rows:
        markup += f"""
<div class="table-wrap">
<table class="data-table">
  <thead><tr><th scope="col">Skill</th><th scope="col">Priority</th><th scope="col">On your resume</th></tr></thead>
  <tbody>{rows}</tbody>
</table>
</div>"""
    else:
        markup += empty_note("CareerAI didn't find any skills it knows in this job ad.")

    markup += section_title("Other skills on your resume", "Not asked for in this ad. Keep the ones that support the role.")
    markup += chips(match.extra_skills, "None found.")
    show(markup)


def _rewrites_tab(feedback):
    markup = section_title(
        "Suggested bullet rewrites",
        "Rewritten for this job. Replace anything in [brackets] with your real numbers.",
        first=True,
    )
    if feedback.bullet_rewrites:
        markup += '<div class="rewrites">'
        for rewrite in feedback.bullet_rewrites:
            markup += f"""
<div class="rewrite">
  <p class="rewrite-label">Current</p>
  <p class="before">{esc(rewrite.get("original", ""))}</p>
  <p class="rewrite-label">Suggested</p>
  <p class="after">{esc(rewrite.get("improved", ""))}</p>
</div>"""
        markup += "</div>"
    else:
        markup += empty_note("Bullet rewrites come from the AI feedback. Add a Gemini API key in the side panel to see them.")
    show(markup)


def _plan_tab(feedback):
    markup = section_title("What to learn next", "Most useful for this job first.", first=True)
    if feedback.learning_plan:
        markup += '<ol class="plan-list">'
        for step in feedback.learning_plan:
            markup += f"""
<li>
  <span class="cell-main">{esc(step.get("skill", ""))}</span>
  <p class="why">{esc(step.get("why", ""))}</p>
  <p>{esc(step.get("how", ""))}</p>
</li>"""
        markup += "</ol>"
    else:
        markup += empty_note("Nothing urgent. You already cover the skills this job asks for.")
    show(markup)


def _ats_tab(ats):
    rows = ""
    for check in ats.checks:
        tip = f'<span class="cell-tip"><b>Fix:</b> {esc(check.tip)}</span>' if check.tip else ""
        rows += f"""
<tr>
  <td><span class="cell-main">{esc(check.label)}</span><span class="cell-note">{esc(check.detail)}</span>{tip}</td>
  <td>{badge(check.status)}<span class="cell-note points-inline">{check.points} / {check.max_points} points</span></td>
  <td class="num">{check.points} / {check.max_points}</td>
</tr>"""

    show(
        section_title(
            f"ATS score: {ats.score} / 100",
            "Applicant tracking systems read the plain text of your resume. "
            "These checks look for what they, and recruiters, expect to find.",
            first=True,
        )
        + f"""
<div class="table-wrap">
<table class="data-table">
  <thead><tr><th scope="col">Check</th><th scope="col">Result</th><th scope="col" class="num">Points</th></tr></thead>
  <tbody>{rows}</tbody>
</table>
</div>"""
    )


def _job_ad_tab(result):
    legend = (
        '<span><mark class="hl found">Skill</mark> On your resume</span>'
        '<span><mark class="hl missing">Skill</mark> Missing must-have</span>'
        '<span><mark class="hl missing soft">Skill</mark> Missing nice-to-have</span>'
    )
    show(f"""
{section_title("The job ad, with skills highlighted", first=True)}
<div class="ad-legend">{legend}</div>
<div class="ad-text">{mark_up_job_ad(result.jd_text, result.match)}</div>
""")


# ----------------------------------------------------------------------
# Whole dashboard
# ----------------------------------------------------------------------

def render_results(result):
    """Show the dashboard for one analysis."""
    with st.container(key="results"):
        show(_kpi_row(result.match, result.ats))
        show(_charts_row(result.match, result.ats))
        show(_feedback_row(result.feedback))

        with st.container(key="details_panel"):
            title_column, button_column = st.columns([0.7, 0.3], vertical_alignment="center")
            with title_column:
                show('<div class="panel-head"><h3>Details</h3><p>Everything behind the scores.</p></div>')
            with button_column:
                st.download_button(
                    "Download report",
                    data=build_markdown_report(result),
                    file_name="careerai-report.md",
                    mime="text/markdown",
                    icon=":material/download:",
                    on_click="ignore",
                    width="stretch",
                )

            skills, rewrites, plan, ats, job_ad = st.tabs(DETAIL_TABS, key="result_tab")
            with skills:
                _skills_tab(result.match)
            with rewrites:
                _rewrites_tab(result.feedback)
            with plan:
                _plan_tab(result.feedback)
            with ats:
                _ats_tab(result.ats)
            with job_ad:
                _job_ad_tab(result)


# ----------------------------------------------------------------------
# Before the first analysis
# ----------------------------------------------------------------------

def _empty_kpi(colour, icon_name, label):
    return f"""
<div class="kpi empty">
  <div class="kpi-top">{icon(icon_name, colour)}<p class="kpi-label">{esc(label)}</p></div>
  <p class="kpi-value">–</p>
  <div class="bar"><span style="width: 0%"></span></div>
  <p class="kpi-note">Waiting for your resume</p>
</div>"""


def render_welcome():
    """The empty dashboard. Returns True if the sample button was clicked."""
    with st.container(key="welcome"):
        show(f"""
<div class="welcome-text">
  <h2>Check how well your resume fits a job</h2>
  <p>
    Add your resume and the job ad in the side panel, then select <b>{CHECK_BUTTON}</b>.
    You'll get a match score, the skills you're missing, an ATS check and AI feedback.
  </p>
  <p class="phone-only">On a phone, open the side panel with the arrow at the top left.</p>
</div>
""")
        clicked = st.button(SAMPLE_BUTTON, type="primary", key="sample_button_main", icon=":material/play_arrow:")

    show(f"""
<div class="kpi-grid">
  {_hero_card(None, "Waiting for your resume", "Your score appears here after the check.")}
  {_empty_kpi("teal", "task_alt", "Must-have skills")}
  {_empty_kpi("orange", "star", "Nice-to-have skills")}
  {_empty_kpi("violet", "fact_check", "ATS score")}
</div>
<div class="feature-grid">
  <div class="feature">{icon("insights", "blue")}<h3>Skill match</h3>
    <p>Finds the skills the job asks for, splits them into must-have and nice-to-have, and checks which your resume shows.</p></div>
  <div class="feature">{icon("fact_check", "violet")}<h3>ATS check</h3>
    <p>Checks contact details, LinkedIn, standard sections, length and whether you show results with numbers.</p></div>
  <div class="feature">{icon("auto_awesome", "orange")}<h3>AI feedback</h3>
    <p>Google Gemini writes a summary, rewrites weak bullets, and suggests keywords and what to learn next.</p></div>
</div>
""")
    return clicked
