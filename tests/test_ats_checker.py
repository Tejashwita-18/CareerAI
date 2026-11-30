import pytest

from src.analysis.ats_checker import (
    check_length,
    check_linkedin,
    check_measurable_results,
    check_resume,
    check_sections,
    count_lines_with_numbers,
    find_phone_number,
)


@pytest.mark.parametrize("text", ["+61 412 345 678", "(02) 9123 4567", "0412 345 678", "+1 (555) 123-4567", "555-123-4567"])
def test_real_phone_numbers(text):
    assert find_phone_number(f"Phone: {text}") == text


@pytest.mark.parametrize("text", ["2019 - 2023", "2020.01 - 2023.05", "Jan 2020 - Mar 2023", "GPA 3.8"])
def test_dates_are_not_phone_numbers(text):
    assert find_phone_number(text) == ""


def test_linkedin_written_out():
    assert check_linkedin("linkedin.com/in/jordan", []).status == "pass"


def test_linkedin_only_as_clickable_link():
    check = check_linkedin("LinkedIn | GitHub", ["https://www.linkedin.com/in/jordan"])
    assert check.status == "warn"
    assert check.points == 5


def test_linkedin_missing():
    assert check_linkedin("no profile here", []).status == "fail"


def test_sections():
    assert check_sections("WORK EXPERIENCE\nx\nEducation & Certifications\nTechnical Skills:\n").status == "pass"
    assert check_sections("Experience\nSkills\n").status == "warn"
    assert check_sections("Hello\nWorld\n").status == "fail"


@pytest.mark.parametrize("words, status", [(150, "fail"), (250, "warn"), (300, "pass"), (1000, "pass"), (1100, "warn"), (1400, "fail")])
def test_length_boundaries(words, status):
    assert check_length(words).status == status


def test_numbers_that_show_results():
    text = (
        "05/2021 - 08/2023 Data Intern at Acme Corp Sydney\n"
        "Cut weekly report time by 30% for the finance team\n"
        "Jan 2020 - Mar 2023 Data Analyst at XYZ Corp\n"
        "Trained 5 new analysts on SQL and Tableau\n"
    )
    assert count_lines_with_numbers(text) == 2


def test_measurable_results_wording():
    assert check_measurable_results("Cut weekly report time by 30% for the team").detail == "Only 1 point uses numbers to show impact."


def test_perfect_resume_scores_100():
    lines = [
        "Jordan Lee | jordan@example.com | +61 412 345 678 | linkedin.com/in/jordan | github.com/jordan",
        "Experience",
    ]
    for number in range(1, 40):
        lines.append(f"Improved a reporting process for team {number} and saved {number * 3} hours each month")
    lines += ["Education", "Master of Data Science", "Skills", "Python, SQL"]
    result = check_resume("\n".join(lines))
    assert result.score == 100
    for check in result.checks:
        assert check.status == "pass"


def test_points_add_up_to_100():
    result = check_resume("nothing useful here")
    total_possible = sum(check.max_points for check in result.checks)
    assert total_possible == 100
    assert result.score == sum(check.points for check in result.checks)
