import pytest

from src.extractors.skill_extractor import extract_skills, find_alternative_groups, find_skills, get_category
from src.extractors.skills_catalog import CASE_SENSITIVE_ALIASES, IMPLIED_SKILLS, SKILL_CATALOG


# ---------------- Bugs from the first version ----------------

@pytest.mark.parametrize("text, wrong_skill", [
    ("Built widgets in JavaScript", "Java"),
    ("Received an award for excellent teamwork", "Excel"),
    ("Profile: github.com/alex", "Git"),
    ("Sparked a reading group on statistics", "Spark"),
    ("Queried MySQL and PostgreSQL databases", "SQL"),
    ("Responsible for reporting to the board", "Reporting"),
])
def test_no_false_matches(text, wrong_skill):
    assert wrong_skill not in find_skills(text)


# ---------------- Spelling variations ----------------

@pytest.mark.parametrize("text, skill", [
    ("Power BI", "Power BI"),
    ("PowerBI", "Power BI"),
    ("Power-BI", "Power BI"),
    ("sklearn", "scikit-learn"),
    ("scikit learn", "scikit-learn"),
    ("REST APIs", "REST APIs"),
    ("Node.js", "Node.js"),
    ("ASP.NET", ".NET"),
    ("C++ and C#", "C++"),
    ("data visualization", "Data Visualisation"),
    ("Postgres", "PostgreSQL"),
    ("k8s", "Kubernetes"),
    ("CI/CD pipelines", "CI/CD"),
])
def test_aliases(text, skill):
    assert skill in find_skills(text)


# ---------------- Words that are also English ----------------

def test_capitalised_words_count():
    skills = find_skills("Tools: Excel, React, Spark")
    assert {"Excel", "React", "Spark"} <= set(skills)


def test_all_caps_resumes():
    assert {"Excel", "React"} <= set(find_skills("SKILLS: EXCEL, REACT"))


def test_ordinary_english_does_not_count():
    skills = find_skills("I excel at teamwork and react quickly to spark ideas")
    assert not {"Excel", "React", "Spark"} & set(skills)


def test_single_letter_languages():
    assert {"R", "C"} <= set(find_skills("Python, R, C/C++"))
    assert "R" not in find_skills("Worked in the R&D team with John R. Smith")
    assert "C" not in find_skills("Wrote C++ and C# services")


# ---------------- Links and grouping ----------------

def test_links_and_emails_are_ignored():
    assert find_skills("github.com/alex · alex@python.org · https://tableau.com") == []


def test_extract_skills_groups_by_category():
    grouped = extract_skills("Python, SQL, AWS")
    assert grouped["Programming"] == ["Python"]
    assert grouped["Data & Analytics"] == ["SQL"]
    assert grouped["Cloud & DevOps"] == ["AWS"]


def test_get_category():
    assert get_category("Python") == "Programming"
    assert get_category("Unknown thing") == "Other"


def test_alternative_groups():
    groups, standalone = find_alternative_groups(
        "Experience with Power BI or Tableau\nAWS, Azure or GCP\nPython and SQL\nPython/R"
    )
    assert ["Power BI", "Tableau"] in groups
    assert ["AWS", "Azure", "GCP"] in groups
    assert ["Python", "R"] in groups
    assert {"Python", "SQL"} <= standalone


# ---------------- Catalogue is consistent ----------------

def all_skill_names():
    names = []
    for skills in SKILL_CATALOG.values():
        names.extend(skills)
    return names


def test_skill_names_are_unique():
    names = all_skill_names()
    assert len(names) == len(set(names))


def test_case_sensitive_aliases_point_to_real_skills():
    names = set(all_skill_names())
    for skill in CASE_SENSITIVE_ALIASES:
        assert skill in names


def test_implied_skills_point_to_real_skills():
    names = set(all_skill_names())
    for skill, implied in IMPLIED_SKILLS.items():
        assert skill in names
        for name in implied:
            assert name in names


def test_every_skill_can_be_found():
    for skills in SKILL_CATALOG.values():
        for name, aliases in skills.items():
            assert aliases or name in CASE_SENSITIVE_ALIASES, f"{name} has no way to be matched"
