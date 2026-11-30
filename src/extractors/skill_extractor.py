"""
Find known skills in a piece of text.

Matching is done on whole words only, so "Java" isn't found inside
"JavaScript", "Git" isn't found inside "github.com", and "Excel" isn't found
inside "excellent". (All three were bugs in the first version.)
"""

import re

from src.extractors.skills_catalog import CASE_SENSITIVE_ALIASES, SKILL_CATALOG


def _alias_to_pattern(alias):
    """
    Build a regex for an alias like "power bi".

    - Whole words only (no letter or digit directly before or after)
    - Spaces also match hyphens or nothing ("power-bi", "powerbi")
    - An optional trailing "s" for plurals ("rest apis")
    """
    words = alias.split()
    escaped_words = []
    for word in words:
        escaped_words.append(re.escape(word))

    body = r"[\s\-]*".join(escaped_words)
    plural = "s?" if alias[-1].isalpha() else ""
    return r"(?<![a-z0-9])" + body + plural + r"(?![a-z0-9])"


def _case_sensitive_pattern(word):
    """
    Build a regex for a word that must match with exact capitals.

    Single letters (C, R) must stand alone, so "C++", "R&D" and the
    initial in "John R. Smith" don't count.
    """
    if len(word) == 1:
        return r"(?<![A-Za-z0-9&.#+'\-])" + re.escape(word) + r"(?![A-Za-z0-9&.#+'\-])"
    return r"(?<![A-Za-z0-9])" + re.escape(word) + r"(?![A-Za-z0-9+#])"


def _build_patterns():
    """Compile every skill's patterns once, when the app starts."""
    compiled = []

    for category, skills in SKILL_CATALOG.items():
        for name, aliases in skills.items():
            patterns = []

            for alias in aliases:
                patterns.append(re.compile(_alias_to_pattern(alias), re.IGNORECASE))

            for word in CASE_SENSITIVE_ALIASES.get(name, []):
                patterns.append(re.compile(_case_sensitive_pattern(word)))
                # Also match all-caps resumes, e.g. "EXCEL" or "REACT".
                if len(word) > 1 and word.upper() != word:
                    patterns.append(re.compile(_case_sensitive_pattern(word.upper())))

            compiled.append((category, name, patterns))

    return compiled


SKILL_PATTERNS = _build_patterns()

# Links and email addresses aren't skill claims ("github.com/alex" doesn't
# mean someone listed GitHub as a skill), so they're removed before matching.
URL_OR_EMAIL = re.compile(
    r"https?://\S+"                                           # full links
    r"|[Ww][Ww][Ww]\.\S+"                                     # www.example.com
    r"|\S+@\S+\.\S+"                                         # email addresses
    r"|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|org|io|dev|app|me|co)\b(?:/\S*)?"  # github.com/name
)

SKILL_TO_CATEGORY = {}
for _category, _name, _patterns in SKILL_PATTERNS:
    SKILL_TO_CATEGORY[_name] = _category


def find_skills(text):
    """
    Return the names of all known skills that appear in the text,
    in catalogue order (so related skills stay together).
    """
    if not text:
        return []

    text = URL_OR_EMAIL.sub(" ", text)

    found = []
    for _category, name, patterns in SKILL_PATTERNS:
        for pattern in patterns:
            if pattern.search(text):
                found.append(name)
                break
    return found


def extract_skills(text):
    """Return the skills in the text grouped by category, e.g. {"Programming": ["Python"]}."""
    grouped = {}
    for name in find_skills(text):
        category = SKILL_TO_CATEGORY[name]
        grouped.setdefault(category, []).append(name)
    return grouped


def get_category(skill_name):
    """The category a skill belongs to, e.g. "Python" -> "Programming"."""
    return SKILL_TO_CATEGORY.get(skill_name, "Other")


# ----------------------------------------------------------------------
# "Either/or" skills, e.g. "Power BI or Tableau"
# ----------------------------------------------------------------------

# Text allowed between skills in a list: commas, slashes, "or", "and/or".
LIST_SEPARATOR = re.compile(r"^\s*(?:,|/|\bor\b|,\s*or\b|\band/or\b|,\s*and/or\b)\s*$", re.IGNORECASE)
OR_WORD = re.compile(r"\bor\b|/", re.IGNORECASE)


def _blank_out_links(text):
    """Replace links with spaces, keeping every other character in place."""
    return URL_OR_EMAIL.sub(lambda match: " " * len(match.group()), text)


def find_skill_mentions(text):
    """
    Return every skill mention as (start, end, skill_name), in reading order.
    When two mentions overlap (e.g. "SQL Server" and "SQL"), the longer wins.
    """
    text = _blank_out_links(text)

    mentions = []
    for _category, name, patterns in SKILL_PATTERNS:
        for pattern in patterns:
            for match in pattern.finditer(text):
                mentions.append((match.start(), match.end(), name))

    # Sort by position, longest first when two start at the same place.
    mentions.sort(key=lambda mention: (mention[0], -(mention[1] - mention[0])))

    kept = []
    last_end = -1
    for start, end, name in mentions:
        if start >= last_end:
            kept.append((start, end, name))
            last_end = end
    return kept


def find_alternative_groups(text):
    """
    Find lists of skills where any one will do, such as "Power BI or Tableau"
    or "AWS, Azure or GCP". Returns (groups, standalone_skills):

    - groups: list of skill-name lists
    - standalone_skills: skills mentioned at least once outside such a list
    """
    groups = []
    standalone = set()

    for line in text.split("\n"):
        mentions = find_skill_mentions(line)
        if not mentions:
            continue

        current = [mentions[0]]
        has_or = False

        for previous, mention in zip(mentions, mentions[1:]):
            between = line[previous[1]:mention[0]]
            if LIST_SEPARATOR.match(between):
                current.append(mention)
                if OR_WORD.search(between):
                    has_or = True
                continue

            _save_group(current, has_or, groups, standalone)
            current = [mention]
            has_or = False

        _save_group(current, has_or, groups, standalone)

    return groups, standalone


def _save_group(mentions, has_or, groups, standalone):
    names = []
    for _start, _end, name in mentions:
        if name not in names:
            names.append(name)

    if has_or and len(names) > 1:
        groups.append(names)
    else:
        for name in names:
            standalone.add(name)
