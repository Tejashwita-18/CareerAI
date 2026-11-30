"""
Basic ATS (Applicant Tracking System) readiness checks.

ATS software reads the plain text of a resume. These checks look for the
things it, and recruiters, expect to find. Points add up to 100.
"""

import re

from src.core.models import ATSCheck, ATSResult

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Digits with optional +, spaces, dots, dashes and brackets, e.g. "+61 412 345 678" or "(02) 9123 4567".
PHONE_CANDIDATE = re.compile(r"\+?\(?\d[\d\s().-]{6,}\d")

# Things that look like phone numbers but are date ranges, e.g. "2019 - 2023".
DATE_RANGE = re.compile(r"^(19|20)\d{2}([./]\d{1,2})?\s*-\s*(19|20)\d{2}([./]\d{1,2})?$")

SECTION_KEYWORDS = {
    "Experience": ["experience", "employment", "work history", "career history", "professional background"],
    "Education": ["education", "academic", "qualifications"],
    "Skills": ["skills", "technical skills", "core competencies", "competencies", "tech stack", "technologies"],
}

PORTFOLIO_SITES = ["github.com", "gitlab.com", "kaggle.com", "behance.net", "dribbble.com", "medium.com", "huggingface.co"]

YEAR_PATTERN = re.compile(r"^(19|20)\d{2}$")
# Dates such as "03/2021" or "12-05-2023" aren't results either.
DATE_PATTERN = re.compile(r"\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b|\b\d{1,2}/\d{4}\b")
NUMBER_PATTERN = re.compile(r"\d+(?:[.,]\d+)?")


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------

def find_phone_number(text):
    """Return the first thing that looks like a real phone number, or ''."""
    for match in PHONE_CANDIDATE.finditer(text):
        candidate = match.group().strip()
        digit_count = sum(1 for character in candidate if character.isdigit())

        if digit_count < 9 or digit_count > 15:
            continue
        if DATE_RANGE.match(candidate):
            continue
        return candidate
    return ""


def find_sections(text):
    """Return the standard resume sections that have a heading."""
    found = []
    for line in text.split("\n"):
        heading = re.sub(r"[^a-z &/]", "", line.lower()).strip()
        if not heading or len(heading.split()) > 5:
            continue
        for section, keywords in SECTION_KEYWORDS.items():
            if section in found:
                continue
            for keyword in keywords:
                if keyword in heading:
                    found.append(section)
                    break
    return found


def count_lines_with_numbers(text):
    """
    Count lines that use numbers to show results, like "cut costs by 20%"
    or "trained 5 new analysts". Years and contact lines don't count.
    """
    count = 0
    for line in text.split("\n"):
        if len(line.split()) < 6:
            continue
        if EMAIL_PATTERN.search(line) or find_phone_number(line):
            continue

        line_without_dates = DATE_PATTERN.sub(" ", line)
        has_result_number = False
        for number in NUMBER_PATTERN.findall(line_without_dates):
            if not YEAR_PATTERN.match(number):
                has_result_number = True
                break

        if has_result_number:
            count += 1
    return count


def _all_text_and_links(text, links):
    return (text + "\n" + "\n".join(links)).lower()


# ----------------------------------------------------------------------
# Individual checks
# ----------------------------------------------------------------------

def check_email(text):
    match = EMAIL_PATTERN.search(text)
    if match:
        return ATSCheck("email", "Email address", "pass", 10, 10, f"Found {match.group()}")
    return ATSCheck("email", "Email address", "fail", 0, 10, "No email address found.",
                    "Add a professional email address at the top of your resume.")


def check_phone(text):
    phone = find_phone_number(text)
    if phone:
        return ATSCheck("phone", "Phone number", "pass", 10, 10, f"Found {phone}")
    return ATSCheck("phone", "Phone number", "fail", 0, 10, "No phone number found.",
                    "Add a phone number with your country code, e.g. +61 412 345 678.")


def check_linkedin(text, links):
    if "linkedin.com/" in text.lower():
        return ATSCheck("linkedin", "LinkedIn profile", "pass", 10, 10, "LinkedIn URL is written out in full.")

    for link in links:
        if "linkedin.com" in link.lower():
            return ATSCheck(
                "linkedin", "LinkedIn profile", "warn", 5, 10,
                "LinkedIn is only a clickable link, so ATS software may not see the address.",
                "Write the address as text too, e.g. linkedin.com/in/your-name.",
            )

    if "linkedin" in text.lower():
        return ATSCheck(
            "linkedin", "LinkedIn profile", "warn", 5, 10,
            "LinkedIn is mentioned, but the profile address isn't included.",
            "Add the full address, e.g. linkedin.com/in/your-name.",
        )

    return ATSCheck("linkedin", "LinkedIn profile", "fail", 0, 10, "No LinkedIn profile found.",
                    "Add your LinkedIn profile address (linkedin.com/in/your-name).")


def check_portfolio(text, links):
    everything = _all_text_and_links(text, links)
    for site in PORTFOLIO_SITES:
        if site in everything:
            return ATSCheck("portfolio", "GitHub or portfolio", "pass", 5, 5, f"Found a {site} link.")

    for link in links:
        lowered = link.lower()
        if lowered.startswith("http") and "linkedin.com" not in lowered:
            return ATSCheck("portfolio", "GitHub or portfolio", "pass", 5, 5, "Found a website link.")

    return ATSCheck("portfolio", "GitHub or portfolio", "fail", 0, 5, "No GitHub or portfolio link found.",
                    "Optional, but a GitHub or portfolio link helps you stand out for technical roles.")


def check_sections(text):
    found = find_sections(text)
    missing = [section for section in SECTION_KEYWORDS if section not in found]

    if not missing:
        return ATSCheck("sections", "Standard sections", "pass", 25, 25,
                        "Has Experience, Education and Skills headings.")

    found_text = ", ".join(found) if found else "none"
    tip = "Add clear headings for: " + ", ".join(missing) + ". ATS software uses them to sort your details."
    if len(found) == 2:
        return ATSCheck("sections", "Standard sections", "warn", 15, 25,
                        f"Found {found_text}; missing {', '.join(missing)}.", tip)
    return ATSCheck("sections", "Standard sections", "fail", 0, 25,
                    f"Found: {found_text}.", tip)


def check_length(word_count):
    if 300 <= word_count <= 1000:
        return ATSCheck("length", "Resume length", "pass", 20, 20, f"{word_count} words — a good length.")
    if 200 <= word_count < 300:
        return ATSCheck("length", "Resume length", "warn", 10, 20, f"{word_count} words — a little short.",
                        "Aim for 300–1000 words. Add detail to your projects and experience.")
    if 1000 < word_count <= 1300:
        return ATSCheck("length", "Resume length", "warn", 10, 20, f"{word_count} words — a little long.",
                        "Aim for 300–1000 words (1–2 pages). Trim older or less relevant points.")
    if word_count < 200:
        return ATSCheck("length", "Resume length", "fail", 0, 20, f"{word_count} words — too short.",
                        "Aim for 300–1000 words. Describe what you did and the results.")
    return ATSCheck("length", "Resume length", "fail", 0, 20, f"{word_count} words — too long.",
                    "Aim for 300–1000 words (1–2 pages). Keep the most relevant points.")


def check_measurable_results(text):
    count = count_lines_with_numbers(text)
    if count >= 3:
        return ATSCheck("results", "Measurable results", "pass", 20, 20,
                        f"{count} points use numbers to show impact.")
    if count >= 1:
        if count == 1:
            detail = "Only 1 point uses numbers to show impact."
        else:
            detail = f"Only {count} points use numbers to show impact."
        return ATSCheck("results", "Measurable results", "warn", 10, 20, detail,
                        "Add numbers to more points, e.g. “cut report time by 30%” or “served 2,000 users”.")
    return ATSCheck("results", "Measurable results", "fail", 0, 20, "No points use numbers to show impact.",
                    "Add numbers where you can, e.g. “cut report time by 30%” or “served 2,000 users”.")


# ----------------------------------------------------------------------
# All checks
# ----------------------------------------------------------------------

def check_resume(text, links=None):
    """Run every check and return the total score and the checklist."""
    links = links or []

    checks = [
        check_email(text),
        check_phone(text),
        check_linkedin(text, links),
        check_portfolio(text, links),
        check_sections(text),
        check_length(len(text.split())),
        check_measurable_results(text),
    ]

    score = 0
    for check in checks:
        score += check.points

    return ATSResult(score=score, checks=checks)
