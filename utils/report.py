"""
Generates a downloadable PDF summary of an analysis result using reportlab.
Kept isolated from app.py so the UI layer doesn't need to know about
PDF layout details.
"""
from __future__ import annotations

from io import BytesIO
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    ListFlowable,
    ListItem,
)

from utils.scoring import score_band


def _bullet_list(items, styles):
    if not items:
        return Paragraph("None identified.", styles["Normal"])
    return ListFlowable(
        [ListItem(Paragraph(str(item), styles["Normal"])) for item in items],
        bulletType="bullet",
    )


def build_pdf_report(result: Dict[str, Any], resume_filename: str = "resume") -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#1e1b4b"))
    heading_style = ParagraphStyle("HeadingStyle", parent=styles["Heading2"], textColor=colors.HexColor("#4338ca"))

    overall_score = result.get("overall_score", 0)
    ats_score = result.get("ats_score", 0)
    skills_match = result.get("skills_match", 0)
    experience_match = result.get("experience_match", 0)

    story = []
    story.append(Paragraph("AI Resume Analysis Report", title_style))
    story.append(Paragraph(f"Source file: {resume_filename}", styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph(f"Overall Fit: {score_band(overall_score)} ({overall_score}%)", heading_style))
    score_table_data = [
        ["Metric", "Score"],
        ["Overall Match", f"{overall_score}%"],
        ["ATS Readiness", f"{ats_score}%"],
        ["Skill Match", f"{skills_match}%"],
        ["Experience Match", f"{experience_match}%"],
    ]
    score_table = Table(score_table_data, colWidths=[3 * inch, 2 * inch])
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(score_table)
    story.append(Spacer(1, 0.25 * inch))

    story.append(Paragraph("Summary", heading_style))
    story.append(Paragraph(result.get("summary", "N/A"), styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Matched Skills", heading_style))
    story.append(_bullet_list(result.get("matched_skills", []), styles))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Missing Skills", heading_style))
    story.append(_bullet_list(result.get("missing_skills", []), styles))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Insights", heading_style))
    story.append(_bullet_list(result.get("insights", []), styles))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Improvement Areas", heading_style))
    story.append(_bullet_list(result.get("improvement_areas", []), styles))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Suggested Jobs", heading_style))
    story.append(_bullet_list(result.get("suggested_jobs", []), styles))
    story.append(Spacer(1, 0.15 * inch))

    if result.get("suggested_project"):
        story.append(Paragraph("Suggested Project", heading_style))
        story.append(Paragraph(result["suggested_project"], styles["Normal"]))
        story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Interview Questions", heading_style))
    story.append(_bullet_list(result.get("interview_questions", []), styles))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
