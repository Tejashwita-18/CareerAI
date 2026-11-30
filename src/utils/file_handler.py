"""
Read text out of PDF, Word (.docx) and plain-text files.

Everything works on the file's bytes in memory, so nothing is written to disk.
"""

import codecs
import io
from pathlib import Path

import pdfplumber

from src.config import MAX_FILE_MB, MAX_PDF_PAGES
from src.core.models import DocumentText, InputError
from src.utils.text_cleaner import clean_text

# A PDF with less text than this is almost certainly a scanned image.
MIN_PDF_CHARACTERS = 50

SCANNED_PDF_MESSAGE = (
    "This PDF looks like a scanned image, so there's no text to read. "
    "Export it as a text-based PDF (for example, File → Save as PDF in Word "
    "or Google Docs) and try again."
)


def get_extension(file_name):
    """Lower-case file extension without the dot, e.g. 'pdf'."""
    return Path(file_name or "").suffix.lower().lstrip(".")


def check_file_size(data, file_name):
    """Reject empty files and files over the size limit."""
    if not data:
        raise InputError(f"“{file_name}” is empty.")

    size_mb = len(data) / (1024 * 1024)
    if size_mb > MAX_FILE_MB:
        raise InputError(
            f"“{file_name}” is {size_mb:.1f} MB. Please use a file under {MAX_FILE_MB} MB."
        )


# ----------------------------------------------------------------------
# Plain text
# ----------------------------------------------------------------------

def decode_text(data):
    """
    Turn raw bytes into text, whatever encoding the file was saved in.

    Windows tools often save text as UTF-16 or Windows-1252 instead of UTF-8,
    which is what made the old version crash on some job description files.
    """
    if data.startswith(codecs.BOM_UTF8):
        return data[len(codecs.BOM_UTF8):].decode("utf-8", errors="replace")

    if data.startswith(codecs.BOM_UTF16_LE) or data.startswith(codecs.BOM_UTF16_BE):
        return data.decode("utf-16", errors="replace")

    # UTF-16 without a BOM: every other byte is a zero for English text.
    if len(data) >= 4 and data.count(b"\x00") > len(data) // 4:
        if data[1:2] == b"\x00":
            return data.decode("utf-16-le", errors="replace")
        return data.decode("utf-16-be", errors="replace")

    for encoding in ["utf-8", "cp1252"]:
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue

    # latin-1 can decode any byte, so this always works.
    return data.decode("latin-1")


# ----------------------------------------------------------------------
# PDF
# ----------------------------------------------------------------------

def _read_pdf_with_pdfium(data):
    """Second-chance text extraction for PDFs that pdfplumber struggles with."""
    try:
        import pypdfium2 as pdfium
    except ImportError:
        return ""

    text_parts = []
    try:
        pdf = pdfium.PdfDocument(data)
        page_count = min(len(pdf), MAX_PDF_PAGES)
        for index in range(page_count):
            text_page = pdf[index].get_textpage()
            text_parts.append(text_page.get_text_range())
        pdf.close()
    except Exception:
        return ""

    return "\n".join(text_parts)


def read_pdf(data, file_name="document.pdf"):
    """Extract text and hyperlinks from a PDF."""
    text_parts = []
    links = []

    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for page in pdf.pages[:MAX_PDF_PAGES]:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)

                for link in page.hyperlinks:
                    uri = link.get("uri")
                    if uri and uri not in links:
                        links.append(uri)
    except Exception:
        raise InputError(
            f"Couldn't open “{file_name}”. It may be damaged or password-protected. "
            "If it has a password, save a copy without one and try again."
        )

    text = clean_text("\n".join(text_parts))

    if len(text) < MIN_PDF_CHARACTERS:
        text = clean_text(_read_pdf_with_pdfium(data))

    if len(text) < MIN_PDF_CHARACTERS:
        raise InputError(SCANNED_PDF_MESSAGE)

    return DocumentText(text=text, links=links, source=file_name)


# ----------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------

def read_docx(data, file_name="document.docx"):
    """Extract text (including tables) and hyperlinks from a .docx file."""
    try:
        import docx
        document = docx.Document(io.BytesIO(data))
    except Exception:
        raise InputError(
            f"Couldn't open “{file_name}”. Make sure it's a .docx file "
            "(older .doc files aren't supported; open it in Word and Save As .docx)."
        )

    lines = []
    for paragraph in document.paragraphs:
        lines.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            cells = []
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text and cell_text not in cells:
                    cells.append(cell_text)
            lines.append(" | ".join(cells))

    links = []
    for relationship in document.part.rels.values():
        if relationship.reltype.endswith("/hyperlink"):
            target = relationship.target_ref
            if target and target not in links:
                links.append(target)

    text = clean_text("\n".join(lines))
    if not text:
        raise InputError(f"“{file_name}” doesn't seem to contain any text.")

    return DocumentText(text=text, links=links, source=file_name)


# ----------------------------------------------------------------------
# Any supported file
# ----------------------------------------------------------------------

def read_document(file_name, data, allowed_types):
    """
    Read any supported file and return its text.

    Raises InputError with a friendly message if the file can't be used.
    """
    extension = get_extension(file_name)

    if extension not in allowed_types:
        allowed = ", ".join("." + item for item in allowed_types)
        raise InputError(f"“{file_name}” isn't a supported file type. Please use {allowed}.")

    check_file_size(data, file_name)

    if extension == "pdf":
        return read_pdf(data, file_name)

    if extension == "docx":
        return read_docx(data, file_name)

    text = clean_text(decode_text(data))
    if not text:
        raise InputError(f"“{file_name}” doesn't seem to contain any text.")
    return DocumentText(text=text, links=[], source=file_name)
