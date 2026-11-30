"""
Compare the skills in a resume with the skills a job asks for.
"""

from src.config import PREFERRED_SKILL_WEIGHT
from src.core.models import SkillMatch
from src.extractors.skill_extractor import find_alternative_groups, find_skills, get_category
from src.extractors.skills_catalog import IMPLIED_SKILLS
from src.parsers.jd_parser import split_required_preferred


def round_half_up(value):
    """Round to the nearest whole number, with .5 always going up (62.5 -> 63)."""
    return int(value + 0.5)


def calculate_match_score(required_matched, required_total, preferred_matched, preferred_total):
    """
    Match score from 0 to 100.

    Required skills count fully; nice-to-have skills count half:

        score = (required matched + 0.5 × preferred matched)
                / (required total + 0.5 × preferred total) × 100
    """
    earned = required_matched + PREFERRED_SKILL_WEIGHT * preferred_matched
    possible = required_total + PREFERRED_SKILL_WEIGHT * preferred_total

    if possible == 0:
        return 0
    return round_half_up(earned / possible * 100)


def add_implied_skills(skills):
    """
    Return {implied_skill: skill_that_implies_it} for skills that aren't
    written in the resume but are shown by another skill (MySQL -> SQL).
    """
    implied_by = {}
    for skill in skills:
        for implied in IMPLIED_SKILLS.get(skill, []):
            if implied not in skills and implied not in implied_by:
                implied_by[implied] = skill
    return implied_by


def find_covered_alternatives(jd_text, resume_skills):
    """
    For "either/or" lists like "Power BI or Tableau": if the resume has one
    of them, the others aren't needed. Returns {skill_not_needed: skill_used}.

    A skill that the job also mentions on its own elsewhere (for example
    "build dashboards in Power BI") is still needed, so it's not included.
    """
    groups, standalone = find_alternative_groups(jd_text)

    covered_by = {}
    for group in groups:
        skills_they_have = [skill for skill in group if skill in resume_skills]
        if not skills_they_have:
            continue
        for skill in group:
            if skill not in resume_skills and skill not in standalone:
                covered_by[skill] = skills_they_have[0]
    return covered_by


def match_skills(resume_text, jd_text):
    """Find which of the job's skills the resume has and which it's missing."""
    written_skills = find_skills(resume_text)
    implied_by = add_implied_skills(written_skills)
    resume_skills = written_skills + list(implied_by)

    covered_by = find_covered_alternatives(jd_text, resume_skills)

    required_text, preferred_text = split_required_preferred(jd_text)
    required_skills = []
    for skill in find_skills(required_text):
        if skill not in covered_by:
            required_skills.append(skill)

    preferred_skills = []
    for skill in find_skills(preferred_text):
        # If a skill is mentioned as required anywhere, it counts as required.
        if skill not in required_skills and skill not in covered_by:
            preferred_skills.append(skill)

    required_matched = []
    required_missing = []
    for skill in required_skills:
        if skill in resume_skills:
            required_matched.append(skill)
        else:
            required_missing.append(skill)

    preferred_matched = []
    preferred_missing = []
    for skill in preferred_skills:
        if skill in resume_skills:
            preferred_matched.append(skill)
        else:
            preferred_missing.append(skill)

    job_skills = required_skills + preferred_skills
    extra_skills = []
    for skill in written_skills:
        if skill not in job_skills:
            extra_skills.append(skill)

    # Only keep "via" notes for skills the job actually asked for.
    relevant_implied = {}
    for skill, source in implied_by.items():
        if skill in job_skills:
            relevant_implied[skill] = source

    score = calculate_match_score(
        len(required_matched),
        len(required_skills),
        len(preferred_matched),
        len(preferred_skills),
    )

    categories = {}
    for skill in resume_skills + job_skills:
        categories[skill] = get_category(skill)

    return SkillMatch(
        score=score,
        required_matched=required_matched,
        required_missing=required_missing,
        preferred_matched=preferred_matched,
        preferred_missing=preferred_missing,
        extra_skills=extra_skills,
        skill_categories=categories,
        implied_by=relevant_implied,
        covered_by=covered_by,
    )
