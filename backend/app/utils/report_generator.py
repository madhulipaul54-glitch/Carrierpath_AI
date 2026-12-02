from io import BytesIO
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.analysis import ResumeAnalysis


def generate_analysis_pdf_report(analysis: ResumeAnalysis, candidate_name: str, candidate_email: str) -> bytes:
    """Generate a structured, professional PDF analysis report using ReportLab."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CareerPathTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#1B2A4A"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "CareerPathSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#5B4B8A"),
        spaceAfter=14,
    )
    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#1B2A4A"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyTextClean",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#222222"),
    )

    elements = []
    elements.append(Paragraph("CareerPath AI — Resume Analysis Report", title_style))
    elements.append(
        Paragraph(
            f"Candidate: <b>{candidate_name}</b> ({candidate_email}) | "
            f"Target Role: <b>{analysis.target_role_title}</b>",
            subtitle_style,
        )
    )

    # Summary Table
    summary_data = [
        ["Metric", "Result"],
        ["Estimated ATS Compatibility Score", f"{analysis.ats_score}/100 ({analysis.score_label})"],
        ["Job Readiness Assessment", f"{analysis.readiness_category} ({analysis.readiness_score}/100)"],
        ["Resume File", analysis.resume.original_filename if analysis.resume else "N/A"],
        ["Analyzed On", analysis.created_at.strftime("%Y-%m-%d %H:%M UTC")],
    ]
    summary_table = Table(summary_data, colWidths=[2.6 * inch, 4.5 * inch])
    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B2A4A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5D9E6")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8F9FC")),
            ("PADDING", (0, 0), (-1, -1), 7),
        ])
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 10))

    # Readiness Explanation
    elements.append(Paragraph("Job Readiness Assessment", heading_style))
    elements.append(Paragraph(analysis.readiness_explanation, body_style))

    # ATS Category Breakdown
    if analysis.ats_detail:
        d = analysis.ats_detail
        elements.append(Paragraph("ATS Score Breakdown", heading_style))
        breakdown_data = [
            ["Category", "Weight", "Score"],
            ["Job Description Keyword Match", "25%", f"{d.keyword_match_score}/100"],
            ["Technical Skills Match", "25%", f"{d.technical_skills_score}/100"],
            ["Project Relevance", "15%", f"{d.project_relevance_score}/100"],
            ["Education Match", "10%", f"{d.education_match_score}/100"],
            ["Experience Relevance", "10%", f"{d.experience_relevance_score}/100"],
            ["Resume Structure", "10%", f"{d.resume_structure_score}/100"],
            ["Readability & Formatting", "5%", f"{d.readability_formatting_score}/100"],
        ]
        breakdown_table = Table(breakdown_data, colWidths=[3.8 * inch, 1.3 * inch, 2.0 * inch])
        breakdown_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5B4B8A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5D9E6")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])
        )
        elements.append(breakdown_table)

    # Skills
    matched = [s.name for s in analysis.skills if s.status == "matched"]
    missing = [s.name for s in analysis.skills if s.status == "missing"]
    recommended = [s.name for s in analysis.skills if s.status == "recommended"]

    elements.append(Paragraph("Skill Gap Analysis", heading_style))
    elements.append(Paragraph(f"<b>Matched Skills:</b> {', '.join(matched) or 'None detected'}", body_style))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(f"<b>Missing Required Skills:</b> {', '.join(missing) or 'None'}", body_style))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(f"<b>Recommended Skills:</b> {', '.join(recommended) or 'None'}", body_style))

    # Section Evaluation
    elements.append(Paragraph("Resume Section-Wise Evaluation", heading_style))
    sec_rows: List[List[str]] = [["Section", "Status", "Score"]]
    for sec in analysis.section_analysis or []:
        sec_rows.append([sec.get("section_name", ""), sec.get("status", ""), f"{sec.get('score', 0)}/100"])
    sec_table = Table(sec_rows, colWidths=[3.8 * inch, 1.5 * inch, 1.8 * inch])
    sec_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B2A4A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5D9E6")),
            ("PADDING", (0, 0), (-1, -1), 5),
        ])
    )
    elements.append(sec_table)

    # Recommendations
    elements.append(Paragraph("Personalized Recommendations", heading_style))
    for idx, rec in enumerate(analysis.recommendations, start=1):
        elements.append(
            Paragraph(
                f"<b>{idx}. [{rec.priority.upper()}] {rec.title}</b> ({rec.section_name})<br/>"
                f"{rec.description} <i>Action: {rec.action_item}</i>",
                body_style,
            )
        )
        elements.append(Spacer(1, 5))

    elements.append(Spacer(1, 8))
    elements.append(
        Paragraph(
            "<i>Disclaimer: CareerPath AI provides an estimated ATS compatibility score and readiness assessment "
            "for resume preparation purposes only, and does not represent an actual employer ATS decision.</i>",
            body_style,
        )
    )

    doc.build(elements)
    return buffer.getvalue()
