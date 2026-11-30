"""
Create the fictional sample resume used by the "Try a sample" button.

Run from the project root:  python scripts/make_sample_resume.py
Needs reportlab:            pip install -r requirements-dev.txt
"""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer

OUTPUT = Path(__file__).resolve().parent.parent / "assets" / "samples" / "sample_resume.pdf"

ACCENT = HexColor("#3730A3")
GREY = HexColor("#4B5563")

name_style = ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=20, leading=24, alignment=TA_CENTER)
contact_style = ParagraphStyle("contact", fontName="Helvetica", fontSize=9, leading=12, alignment=TA_CENTER, textColor=GREY)
heading_style = ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=ACCENT, spaceBefore=8, spaceAfter=2)
role_style = ParagraphStyle("role", fontName="Helvetica-Bold", fontSize=10, leading=13, spaceBefore=4)
body_style = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=13)


def heading(text):
    return [Paragraph(text.upper(), heading_style), HRFlowable(width="100%", thickness=0.6, color=ACCENT, spaceAfter=4)]


def bullets(items):
    flow_items = []
    for item in items:
        flow_items.append(ListItem(Paragraph(item, body_style), leftIndent=10))
    return ListFlowable(flow_items, bulletType="bullet", start="•", leftIndent=10, bulletFontSize=8)


story = [
    Paragraph("Jordan Lee", name_style),
    Paragraph(
        "Sydney, NSW &nbsp;|&nbsp; jordan.lee@example.com &nbsp;|&nbsp; +61 412 345 678 &nbsp;|&nbsp; "
        "linkedin.com/in/jordan-lee-example &nbsp;|&nbsp; github.com/jordanlee-example",
        contact_style,
    ),
    Spacer(1, 4),
]

story += heading("Summary")
story.append(Paragraph(
    "Data science graduate who turns messy data into clear answers. Comfortable across the full analysis "
    "workflow, from writing SQL and cleaning data in Python to building Tableau dashboards and explaining "
    "results to non-technical teams.", body_style))

story += heading("Skills")
story.append(Paragraph(
    "<b>Languages:</b> Python, SQL &nbsp;&nbsp; <b>Data:</b> Pandas, NumPy, scikit-learn, Jupyter, PostgreSQL &nbsp;&nbsp; "
    "<b>Visualisation:</b> Tableau, Matplotlib, Excel &nbsp;&nbsp; <b>Methods:</b> Statistics, A/B testing, regression analysis &nbsp;&nbsp; "
    "<b>Tools:</b> Git, GitHub", body_style))

story += heading("Experience")
story.append(Paragraph("Data Analyst Intern — Northwind Retail Group, Sydney &nbsp;<font color='#6B7280'>Nov 2024 – Feb 2025</font>", role_style))
story.append(bullets([
    "Wrote SQL queries on PostgreSQL to track weekly sales for 40 stores, replacing a manual spreadsheet process.",
    "Built a Tableau dashboard used by 12 store managers to spot stock shortages, cutting reporting time by 30%.",
    "Cleaned and merged three years of transaction data (2.1 million rows) in Python with Pandas.",
    "Presented findings to the regional operations team every fortnight.",
]))
story.append(Paragraph("Research Assistant — School of Data Science, Example University &nbsp;<font color='#6B7280'>Mar 2024 – Oct 2024</font>", role_style))
story.append(bullets([
    "Ran A/B testing analysis for a student-support pilot with 1,200 participants using regression analysis.",
    "Automated a weekly data quality check in Python, reducing manual review from 4 hours to 30 minutes.",
    "Documented methods and code in Jupyter notebooks shared on GitHub.",
]))

story += heading("Projects")
story.append(Paragraph("Customer churn prediction", role_style))
story.append(bullets([
    "Trained a scikit-learn model on 7,000 telecom customers that identified 78% of churners in testing.",
    "Explained the main drivers of churn in a short report with Matplotlib charts.",
]))
story.append(Paragraph("Sydney housing price explorer", role_style))
story.append(bullets([
    "Collected and cleaned 15,000 property listings and analysed price trends by suburb with SQL and Pandas.",
]))

story += heading("Education")
story.append(Paragraph("Master of Data Science — Example University &nbsp;<font color='#6B7280'>2023 – 2025</font>", role_style))
story.append(Paragraph("Coursework: statistical modelling, machine learning, database design, data visualisation.", body_style))
story.append(Paragraph("Bachelor of Commerce (Business Analytics) — Example University &nbsp;<font color='#6B7280'>2019 – 2022</font>", role_style))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
document = SimpleDocTemplate(str(OUTPUT), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                             title="Jordan Lee - Sample Resume", author="CareerAI sample")
document.build(story)
print(f"Saved {OUTPUT}")
