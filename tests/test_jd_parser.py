from pathlib import Path

import pytest

from src.core.models import InputError
from src.parsers.jd_parser import parse_jd_file, parse_jd_text, split_required_preferred

SAMPLE_JOB = Path(__file__).resolve().parent.parent / "assets" / "samples" / "sample_job.txt"


def test_pasted_text_is_cleaned():
    job = parse_jd_text("  Data Analyst role. We need Python, SQL and Tableau skills for our team in Sydney today.  ")
    assert job.text.startswith("Data Analyst role")
    assert job.source == "Pasted text"


def test_empty_paste_is_rejected():
    with pytest.raises(InputError, match="paste"):
        parse_jd_text("   ")


def test_very_short_job_is_rejected():
    with pytest.raises(InputError, match="very short"):
        parse_jd_text("Python developer")


def test_sample_job_file():
    job = parse_jd_file("sample_job.txt", SAMPLE_JOB.read_bytes())
    assert "Graduate Data Analyst" in job.text


def test_nice_to_have_section_is_preferred():
    required, preferred = split_required_preferred(
        "Requirements:\n- Python\n- SQL\nNice to have\n- Airflow\n- AWS\nResponsibilities\n- Build reports in Excel"
    )
    assert "Python" in required and "Excel" in required
    assert "Airflow" in preferred and "AWS" in preferred
    assert "Airflow" not in required


def test_heading_with_text_on_same_line():
    required, preferred = split_required_preferred("Skills: Python, SQL\nNice to have: Kafka, dbt")
    assert required.strip() == "Python, SQL"
    assert preferred.strip() == "Kafka, dbt"


def test_single_bullet_marked_as_a_plus():
    required, preferred = split_required_preferred("- Python\n- Experience with Kafka is a plus\n- Tableau (preferred)")
    assert "Kafka" in preferred and "Tableau" in preferred
    assert "Kafka" not in required


def test_sentence_starting_with_heading_word_is_not_a_heading():
    # "Experience" is a heading word, but this is a normal bullet.
    required, preferred = split_required_preferred("Desirable\n- Airflow\nExperience with Python and SQL required")
    assert "Airflow" in preferred
    assert "Python and SQL" in preferred  # still inside the Desirable section


def test_benefits_section_is_ignored():
    required, preferred = split_required_preferred(
        "Requirements\n- SQL\nWhat we offer\n- Mentoring from senior staff\n- Free Excel training"
    )
    assert "SQL" in required
    assert "Mentoring" not in required and "Excel" not in required
    assert "Mentoring" not in preferred


def test_markdown_headings():
    required, preferred = split_required_preferred("## Preferred Qualifications\n- AWS\n## Key Skills & Experience\n- Python")
    assert "AWS" in preferred
    assert "Python" in required


def test_no_sections_means_everything_required():
    required, preferred = split_required_preferred("We need Python and SQL.")
    assert required == "We need Python and SQL."
    assert preferred == ""
