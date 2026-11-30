"""Small helpers for building test files in memory."""

import io

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def make_pdf(lines, link=None):
    """Create a simple text PDF. Optionally add a clickable link."""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    y = 800
    for line in lines:
        pdf.drawString(50, y, line)
        y -= 16
    if link:
        pdf.drawString(50, y, "My profile")
        pdf.linkURL(link, (50, y - 2, 150, y + 12), relative=0)
    pdf.save()
    return buffer.getvalue()


def make_blank_pdf():
    """A PDF with no text at all, like a scanned image."""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.rect(50, 50, 200, 200)
    pdf.save()
    return buffer.getvalue()


def make_docx(paragraphs, table_rows=None, link=None):
    """Create a .docx file in memory."""
    import docx
    from docx.opc.constants import RELATIONSHIP_TYPE

    document = docx.Document()
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    if table_rows:
        table = document.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        for row_index, row in enumerate(table_rows):
            for col_index, value in enumerate(row):
                table.cell(row_index, col_index).text = value
    if link:
        document.part.relate_to(link, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)

    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


RESUME_LINES = [
    "Jordan Lee",
    "jordan@example.com | +61 412 345 678 | linkedin.com/in/jordan",
    "Experience",
    "Data Analyst Intern at Northwind, built Tableau dashboards for 12 managers.",
    "Wrote SQL queries in PostgreSQL and cleaned data with Python and Pandas.",
    "Cut weekly reporting time by 30% by automating a spreadsheet process.",
    "Education",
    "Master of Data Science, Example University, 2023 - 2025",
    "Skills",
    "Python, SQL, Tableau, Excel, Statistics, Git",
]
