
from io import BytesIO
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def create_research_pdf(report_text: str) -> bytes:
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph("IntelFlow Research Report", styles["Title"])
    )
    story.append(Spacer(1, 20))

    for line in report_text.split("\n"):
        line = line.strip()

        if not line:
            story.append(Spacer(1, 8))
        elif line.startswith("# "):
            story.append(
                Paragraph(line[2:], styles["Heading1"])
            )
        elif line.startswith("## "):
            story.append(
                Paragraph(line[3:], styles["Heading2"])
            )
        else:
            story.append(
                Paragraph(line, styles["BodyText"])
            )

    doc.build(story)

    return buffer.getvalue()


def create_dashboard_pdf(dashboard_data: dict) -> bytes:
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            dashboard_data.get(
                "dashboard_title", "IntelFlow Dashboard"
            ),
            styles["Title"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "Executive Summary",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        dashboard_data.get("executive_summary", ""),
        styles["BodyText"]
    ))

    story.append(Spacer(1, 20))

    sections = [
        ("Key Insights", "key_insights"),
        ("Market Opportunities", "market_opportunities"),
        ("Competitor Insights", "competitor_insights"),
        ("Customer Insights", "customer_insights"),
        ("Risk Overview", "risk_overview"),
        ("Strategic Recommendations", "strategic_recommendations")
    ]

    for heading, key in sections:
        story.append(Paragraph(heading, styles["Heading2"]))
        story.append(Spacer(1, 8))

        for item in dashboard_data.get(key, []):
            for field, value in item.items():
                story.append(
                    Paragraph(
                        f"<b>{field.replace('_', ' ').title()}:</b> {value}",
                        styles["BodyText"]
                    )
                )
            story.append(Spacer(1, 8))

    doc.build(story)

    return buffer.getvalue()
