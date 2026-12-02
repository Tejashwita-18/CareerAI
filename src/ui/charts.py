"""
Small charts drawn with HTML and CSS (Streamlit removes inline SVG).

Each function returns a string of HTML. Hovering over a bar shows the
skills or points behind it.
"""

from src.extractors.skill_extractor import get_category
from src.ui.components import esc


def donut(percent, label):
    """
    A ring that fills to `percent`, with the number in the middle.
    percent=None draws an empty ring with a dash (no score yet).
    """
    if percent is None:
        return f'<div class="donut" style="--p: 0" role="img" aria-label="{esc(label)}"><span class="donut-value">–</span></div>'

    percent = max(0, min(100, int(percent)))
    return f"""
<div class="donut" style="--p: {percent}" role="img" aria-label="{esc(label)}">
  <span class="donut-value">{percent}<small>%</small></span>
</div>"""


def progress_bar(found, total, colour):
    """A thin bar showing found out of total. colour is a CSS class."""
    percent = round(100 * found / total) if total else 0
    return (
        f'<div class="bar {colour}" role="img" aria-label="{found} of {total}">'
        f'<span style="width: {percent}%"></span></div>'
    )


def _skill_list(skills):
    return ", ".join(skills)


def skills_by_area(match):
    """
    One row per skill area (Programming, Databases, ...): a bar split into
    found, missing must-have and missing nice-to-have skills. Bars share
    one scale, so a longer bar means the ad asks for more skills there.
    """
    areas = {}
    groups = [
        ("found", match.required_matched + match.preferred_matched),
        ("missing", match.required_missing),
        ("soft", match.preferred_missing),
    ]
    for kind, skills in groups:
        for skill in skills:
            area = get_category(skill) or "Other"
            areas.setdefault(area, {"found": [], "missing": [], "soft": []})
            areas[area][kind].append(skill)

    if not areas:
        return '<p class="empty-note">No skills from the catalogue were found in this job ad.</p>'

    def area_size(item):
        counts = item[1]
        return -(len(counts["found"]) + len(counts["missing"]) + len(counts["soft"]))

    rows = sorted(areas.items(), key=area_size)
    largest = -area_size(rows[0])

    html_rows = ""
    for area, counts in rows:
        total = len(counts["found"]) + len(counts["missing"]) + len(counts["soft"])
        segments = ""
        if counts["found"]:
            segments += (
                f'<span class="seg found" style="flex-grow: {len(counts["found"])}" '
                f'title="On your resume: {esc(_skill_list(counts["found"]))}"></span>'
            )
        if counts["missing"]:
            segments += (
                f'<span class="seg missing" style="flex-grow: {len(counts["missing"])}" '
                f'title="Missing must-have: {esc(_skill_list(counts["missing"]))}"></span>'
            )
        if counts["soft"]:
            segments += (
                f'<span class="seg soft" style="flex-grow: {len(counts["soft"])}" '
                f'title="Missing nice-to-have: {esc(_skill_list(counts["soft"]))}"></span>'
            )

        width = round(100 * total / largest)
        found = len(counts["found"])
        html_rows += f"""
<div class="area-row">
  <span class="area-name">{esc(area)}</span>
  <div class="area-track"><div class="stack" style="width: {width}%">{segments}</div></div>
  <span class="area-count">{found} of {total}</span>
</div>"""

    legend = (
        '<div class="legend">'
        '<span><i class="key found"></i>On your resume</span>'
        '<span><i class="key missing"></i>Missing must-have</span>'
        '<span><i class="key soft"></i>Missing nice-to-have</span>'
        "</div>"
    )
    return legend + f'<div class="area-chart">{html_rows}</div>'


def ats_breakdown(ats):
    """One bar per ATS check, filled to the points it scored."""
    rows = ""
    for check in ats.checks:
        percent = round(100 * check.points / check.max_points) if check.max_points else 0
        rows += f"""
<div class="ats-row" title="{esc(check.detail)}">
  <span class="ats-name">{esc(check.label)}</span>
  <div class="ats-track"><span class="ats-fill {check.status}" style="width: {percent}%"></span></div>
  <span class="ats-points">{check.points}/{check.max_points}</span>
</div>"""

    legend = (
        '<div class="legend">'
        '<span><i class="key pass"></i>Passed</span>'
        '<span><i class="key warn"></i>Could be better</span>'
        '<span><i class="key fail"></i>Needs fixing</span>'
        "</div>"
    )
    return legend + f'<div class="ats-chart">{rows}</div>'
