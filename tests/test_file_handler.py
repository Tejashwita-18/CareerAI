import pytest

from src.core.models import InputError
from src.utils.file_handler import decode_text, read_document, read_docx, read_pdf
from tests.helpers import RESUME_LINES, make_blank_pdf, make_docx, make_pdf


# ---------------- Text encodings (the original JD crash) ----------------

def test_decode_utf8():
    assert decode_text("Café – data".encode("utf-8")) == "Café – data"


def test_decode_utf8_with_bom():
    assert decode_text("Hello".encode("utf-8-sig")) == "Hello"


def test_decode_utf16_with_bom():
    assert decode_text("Job description".encode("utf-16")) == "Job description"


def test_decode_utf16_without_bom():
    assert decode_text("Job description".encode("utf-16-le")) == "Job description"


def test_decode_windows_1252_smart_quotes():
    data = "We’re hiring “data” people".encode("cp1252")
    assert decode_text(data) == "We’re hiring “data” people"


def test_decode_never_fails():
    assert isinstance(decode_text(bytes(range(256))), str)


def test_txt_file_in_windows_encoding_is_read():
    data = "Data Analyst – Python and SQL required".encode("cp1252")
    document = read_document("job.txt", data, ["txt"])
    assert "Python and SQL" in document.text


# ---------------- PDF ----------------

def test_read_pdf_text_and_links():
    data = make_pdf(RESUME_LINES, link="https://github.com/jordan")
    document = read_pdf(data, "resume.pdf")
    assert "Jordan Lee" in document.text
    assert "https://github.com/jordan" in document.links


def test_scanned_pdf_gives_clear_error():
    with pytest.raises(InputError, match="scanned image"):
        read_pdf(make_blank_pdf(), "scan.pdf")


def test_broken_pdf_gives_clear_error():
    with pytest.raises(InputError, match="Couldn't open"):
        read_pdf(b"%PDF-1.4 this is not really a pdf", "broken.pdf")


# ---------------- DOCX ----------------

def test_read_docx_paragraphs_tables_and_links():
    data = make_docx(
        ["Jordan Lee", "Skills"],
        table_rows=[["Python", "SQL"], ["Tableau", "Excel"]],
        link="https://linkedin.com/in/jordan",
    )
    document = read_docx(data, "resume.docx")
    assert "Jordan Lee" in document.text
    assert "Python | SQL" in document.text
    assert "https://linkedin.com/in/jordan" in document.links


def test_broken_docx_gives_clear_error():
    with pytest.raises(InputError, match=".docx"):
        read_docx(b"not a zip file", "resume.docx")


# ---------------- Validation ----------------

def test_unsupported_file_type():
    with pytest.raises(InputError, match="supported file type"):
        read_document("resume.png", b"data", ["pdf", "docx"])


def test_empty_file():
    with pytest.raises(InputError, match="empty"):
        read_document("job.txt", b"", ["txt"])


def test_file_too_large():
    with pytest.raises(InputError, match="MB"):
        read_document("job.txt", b"a" * (11 * 1024 * 1024), ["txt"])


def test_extension_is_case_insensitive():
    document = read_document("JOB.TXT", b"Python and SQL", ["txt"])
    assert document.text == "Python and SQL"
