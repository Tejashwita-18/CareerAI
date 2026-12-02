"""
Turn the job ad into HTML with each skill highlighted by its status:

- "found": the skill is on the resume
- "missing": a must-have skill the resume doesn't show
- "missing soft": a nice-to-have skill the resume doesn't show
"""

import html

from src.extractors.skill_extractor import find_skill_mentions
from src.parsers.jd_parser import is_section_heading

MAX_WORDS_SHOWN = 1200


def _skill_kind(skill, match):
    """How a skill should be highlighted, or "" to leave it plain."""
    if skill in match.required_matched or skill in match.preferred_matched:
        return "found"
    if skill in match.required_missing:
        return "missing"
    if skill in match.preferred_missing:
        return "missing soft"
    return ""


def _mark_line(line, match):
    """Escape one line of the job ad and wrap each skill mention in a <mark>."""
    pieces = []
    position = 0

    for start, end, skill in find_skill_mentions(line):
        kind = _skill_kind(skill, match)
        if not kind:
            continue
        pieces.append(html.escape(line[position:start]))
        word = html.escape(line[start:end])
        pieces.append(f'<mark class="hl {kind}" title="{html.escape(skill)}">{word}</mark>')
        position = end

    pieces.append(html.escape(line[position:]))
    return "".join(pieces)


def mark_up_job_ad(text, match):
    """
    Return the job ad as HTML paragraphs with the skills highlighted.

    Very long ads are cut after MAX_WORDS_SHOWN words.
    """
    paragraphs = []
    words_shown = 0
    cut_short = False

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue

        words_in_line = len(line.split())
        if words_shown + words_in_line > MAX_WORDS_SHOWN:
            cut_short = True
            break
        words_shown += words_in_line

        if not paragraphs:
            css_class = "ad-title"            # the first line is usually the job title
        elif line.startswith(("•", "-", "*")):
            css_class = "ad-bullet"
            line = line.lstrip("•-* ").strip()
        elif is_section_heading(line):
            css_class = "ad-heading"
        else:
            css_class = "ad-line"
        paragraphs.append(f'<p class="{css_class}">{_mark_line(line, match)}</p>')

    if cut_short:
        paragraphs.append('<p class="ad-cut">The rest of the ad isn\'t shown here, but it was still checked.</p>')

    return "\n".join(paragraphs)
