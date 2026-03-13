"""
PDF report generation using ReportLab.
Generates a structured engineering report from analysis results.
"""
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime


def generate_pdf_report(analysis: dict, soil_params: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("Urban Foundation Guardian", styles["Title"]))
    story.append(Paragraph("Geotechnical Slope Stability Report", styles["Heading2"]))
    story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles["Normal"]))
    story.append(Spacer(1, 12))

    # Safety factor
    fs = analysis.get("factor_of_safety", "N/A")
    risk = analysis.get("risk_level", "N/A").upper()
    risk_color = {"STABLE": "green", "WARNING": "orange", "HAZARD": "red"}.get(risk, "black")
    story.append(Paragraph(f"<b>Factor of Safety:</b> {fs}", styles["Heading3"]))
    story.append(Paragraph(f'<font color="{risk_color}"><b>Risk Level: {risk}</b></font>', styles["Heading3"]))
    story.append(Spacer(1, 12))

    # Soil parameters table
    params_data = [["Parameter", "Value", "Unit"]] + [
        ["Cohesion (c')", soil_params.get("cohesion", "-"), "kPa"],
        ["Friction Angle (φ')", soil_params.get("friction_angle", "-"), "°"],
        ["Soil Density", soil_params.get("soil_density", "-"), "kg/m³"],
        ["Moisture Content", f"{soil_params.get('moisture', 0)*100:.1f}", "%"],
        ["Slope Angle", soil_params.get("slope_angle", "-"), "°"],
        ["Depth", soil_params.get("depth", "-"), "m"],
    ]
    table = Table(params_data, colWidths=[200, 100, 80])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.black),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))
    story.append(Paragraph("Soil Parameters", styles["Heading3"]))
    story.append(table)
    story.append(Spacer(1, 12))

    # AI recommendations
    ai = analysis.get("ai_recommendations", {})
    if ai:
        story.append(Paragraph("AI Engineering Recommendations", styles["Heading3"]))
        story.append(Paragraph(ai.get("risk_summary", ""), styles["Normal"]))
        story.append(Spacer(1, 6))
        story.append(Paragraph(f"<b>Primary Failure Mode:</b> {ai.get('primary_failure_mode','')}", styles["Normal"]))
        story.append(Spacer(1, 6))
        for rec in ai.get("recommendations", []):
            story.append(Paragraph(
                f"• [{rec.get('priority','').upper()}] {rec.get('description','')} "
                f"(+{rec.get('expected_fs_improvement',0):.2f} Fs, ~${rec.get('estimated_cost_usd',0):,})",
                styles["Normal"],
            ))

    doc.build(story)
    return buffer.getvalue()
