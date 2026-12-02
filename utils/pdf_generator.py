from __future__ import annotations

from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _list_items(items) -> str:
    if not items:
        return "None identified."
    lines = []
    for item in items:
        if isinstance(item, dict):
            lines.append(", ".join(f"{key}: {value}" for key, value in item.items()))
        else:
            lines.append(str(item))
    return "<br/>".join(f"- {line}" for line in lines)


def generate_pdf_report(insights: dict, stats: dict, transcript_name: str = "Meeting") -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Muted", parent=styles["BodyText"], textColor=colors.HexColor("#475569"), leading=15))
    story = []

    story.append(Paragraph("AI Meeting Insights Generator", styles["Title"]))
    story.append(Paragraph(f"Report for {transcript_name}", styles["Muted"]))
    story.append(Paragraph(f"Generated on {datetime.now().strftime('%d %b %Y, %I:%M %p')}", styles["Muted"]))
    story.append(Spacer(1, .22 * inch))

    stats_table = Table(
        [
            ["Duration", "Word Count", "Reading Time", "Speakers", "Actions", "Decisions"],
            [
                stats.get("duration", "N/A"),
                stats.get("word_count", 0),
                stats.get("reading_time", "N/A"),
                stats.get("speakers", 1),
                stats.get("action_items", 0),
                stats.get("decisions", 0),
            ],
        ],
        hAlign="LEFT",
    )
    stats_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
                ("GRID", (0, 0), (-1, -1), .5, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(stats_table)
    story.append(Spacer(1, .25 * inch))

    sections = [
        ("Executive Summary", insights.get("executive_summary", "")),
        ("Key Discussion Points", _list_items(insights.get("key_discussion_points", []))),
        ("Decisions Taken", _list_items(insights.get("decisions_taken", []))),
        ("Action Items", _list_items(insights.get("action_items", []))),
        ("Risks and Blockers", _list_items(insights.get("risks", []) + insights.get("blockers", []))),
        ("Suggestions", _list_items(insights.get("suggestions", []))),
        ("Follow-up Email", insights.get("follow_up_email", {}).get("body", "")),
    ]
    for title, body in sections:
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(Paragraph(str(body).replace("\n", "<br/>"), styles["BodyText"]))
        story.append(Spacer(1, .16 * inch))

    doc.build(story)
    return buffer.getvalue()
