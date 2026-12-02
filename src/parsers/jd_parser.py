"""
Read a job description from pasted text, a file or a web link, and split it
into "required" and "nice to have" parts.
"""

import re

from src.config import JD_FILE_TYPES
from src.core.models import DocumentText, InputError
from src.parsers.url_reader import fetch_job_description
from src.utils.file_handler import read_document
from src.utils.text_cleaner import clean_text

MIN_JD_WORDS = 15

# Headings that start a "nice to have" section.
PREFERRED_HEADINGS = [
    "nice to haves",
    "nice-to-haves",
    "nice to have",
    "nice-to-have",
    "good to have",
    "preferred",
    "desirable",
    "desired",
    "bonus",
    "highly regarded",
    "advantageous",
    "would be a plus",
    "would be great",
    "extra credit",
]

# Headings that end a "nice to have" section.
OTHER_HEADINGS = [
    "required",
    "requirements",
    "requirement",
    "must have",
    "must-have",
    "essential",
    "minimum qualifications",
    "basic qualifications",
    "qualifications",
    "responsibilities",
    "what you'll do",
    "what you will do",
    "what you'll bring",
    "what you will bring",
    "about you",
    "about the role",
    "the role",
    "your role",
    "key skills",
    "skills",
    "who you are",
    "experience",
]

# Headings for parts of the ad that aren't about the candidate (perks, the
# company, how to apply). Skills mentioned there are ignored, so "mentoring
# from senior staff" under "What we offer" isn't treated as a requirement.
IGNORED_HEADINGS = [
    "what we offer",
    "what's in it for you",
    "what we can offer",
    "benefits",
    "perks",
    "why join",
    "why work with us",
    "why you'll love working here",
    "how to apply",
    "about us",
    "about the company",
    "who we are",
    "our culture",
    "our values",
    "equal opportunity",
    "diversity and inclusion",
]

# Words allowed around a heading phrase, e.g. "Preferred *skills and experience*".
HEADING_FILLER_WORDS = {
    "skills", "skill", "qualifications", "qualification", "requirements", "experience",
    "criteria", "attributes", "points", "knowledge", "abilities", "competencies",
    "and", "&", "the", "our", "your", "you", "key", "technical", "core", "to", "team",
    "role", "this", "in", "for", "of", "if", "have", "also", "but", "not",
}

# Phrases inside a single bullet that mark just that bullet as "nice to have".
PREFERRED_PHRASES = [
    "is a plus",
    "are a plus",
    "a bonus",
    "nice to have",
    "nice-to-have",
    "is preferred",
    "are preferred",
    "preferred but not required",
    "is desirable",
    "are desirable",
    "highly regarded",
    "is advantageous",
    "would be advantageous",
    "not essential",
    "not required",
]


def check_jd_length(document):
    """Make sure there's enough text to analyse."""
    if document.word_count < MIN_JD_WORDS:
        raise InputError(
            "The job description is very short. Please include the full posting, "
            "especially the skills and requirements."
        )
    return document


def parse_jd_text(text):
    """Use job description text that the user pasted."""
    text = clean_text(text)
    if not text:
        raise InputError("Please paste the job description text.")
    return check_jd_length(DocumentText(text=text, links=[], source="Pasted text"))


def parse_jd_file(file_name, data):
    """Read a job description from a PDF, DOCX, TXT or MD file."""
    return check_jd_length(read_document(file_name, data, JD_FILE_TYPES))


def parse_jd_url(url):
    """Download and read a job description from a web link."""
    return check_jd_length(fetch_job_description(url))


# ----------------------------------------------------------------------
# Required vs nice-to-have
# ----------------------------------------------------------------------

def _strip_heading_marks(line):
    """Remove bullets, markdown symbols and trailing colons from a line."""
    line = line.strip().lower()
    line = re.sub(r"^[#*•\-–>\s]+", "", line)
    line = line.replace("*", "").strip()
    return line


def _is_heading(text, phrase):
    """
    True if text is just the phrase plus filler words, e.g.
    "preferred qualifications" or "key skills & experience".
    """
    if phrase not in text:
        return False
    remainder = text.replace(phrase, " ")
    for word in re.findall(r"[a-z'&]+", remainder):
        if word not in HEADING_FILLER_WORDS:
            return False
    return True


def _match_heading(line):
    """
    Decide if a line is a section heading.

    Returns (kind, rest) where kind is "preferred", "ignored", "other" or None, and rest
    is any text after a colon on the same line (e.g. "Nice to have: SQL, Git").
    """
    cleaned = _strip_heading_marks(line)
    if not cleaned:
        return None, ""

    heading_part = cleaned
    rest = ""
    if ":" in cleaned:
        heading_part = cleaned.split(":", 1)[0].strip()
        # Keep the original capitals for the text after the colon.
        rest = line.split(":", 1)[1].strip().lstrip("*_ ").strip()

    heading_part = heading_part.rstrip(".").strip()

    for phrase in PREFERRED_HEADINGS:
        if _is_heading(heading_part, phrase):
            return "preferred", rest

    for phrase in IGNORED_HEADINGS:
        if _is_heading(heading_part, phrase):
            return "ignored", rest

    for phrase in OTHER_HEADINGS:
        if _is_heading(heading_part, phrase):
            return "other", rest

    return None, ""


def is_section_heading(line):
    """True if a line is a heading such as "Requirements" or "Nice to have"."""
    kind, rest = _match_heading(line)
    return kind is not None and not rest


def split_required_preferred(text):
    """
    Split a job description into (required_text, preferred_text).

    Lines under headings like "Nice to have" or "Desirable", and single
    bullets like "Experience with Kafka is a plus", count as preferred.
    Lines under headings like "Benefits" or "About us" are left out.
    Everything else counts as required.
    """
    required_lines = []
    preferred_lines = []
    section = "required"      # "required", "preferred" or "ignored"

    for line in text.split("\n"):
        kind, rest = _match_heading(line)

        if kind == "preferred":
            section = "preferred"
            if rest:
                preferred_lines.append(rest)
            continue

        if kind == "ignored":
            section = "ignored"
            continue

        if kind == "other":
            section = "required"
            if rest:
                required_lines.append(rest)
            continue

        if section == "ignored":
            continue

        lowered = line.lower()
        bullet_is_preferred = False
        for phrase in PREFERRED_PHRASES:
            if phrase in lowered:
                bullet_is_preferred = True
                break
        # e.g. "Experience with AWS (preferred)" or "Tableau - desirable"
        if re.search(r"\b(preferred|desirable|advantageous|a plus|a bonus)\W*$", lowered):
            bullet_is_preferred = True

        if section == "preferred" or bullet_is_preferred:
            preferred_lines.append(line)
        else:
            required_lines.append(line)

    return "\n".join(required_lines), "\n".join(preferred_lines)
