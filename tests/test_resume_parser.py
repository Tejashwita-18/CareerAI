from pathlib import Path

import pytest

from src.core.models import InputError
from src.parsers.resume_parser import parse_resume
from tests.helpers import make_pdf

SAMPLE_RESUME = Path(__file__).resolve().parent.parent / "assets" / "samples" / "sample_resume.pdf"


def test_sample_resume_is_read():
    resume = parse_resume("sample_resume.pdf", SAMPLE_RESUME.read_bytes())
    assert "Jordan Lee" in resume.text
    assert resume.word_count > 200


def test_very_short_resume_is_rejected():
    with pytest.raises(InputError, match="only read"):
        parse_resume("tiny.pdf", make_pdf(["Jordan Lee", "Python developer with lots of experience in data"]))


def test_txt_resume_is_not_accepted():
    with pytest.raises(InputError, match="supported file type"):
        parse_resume("resume.txt", b"Jordan Lee")
