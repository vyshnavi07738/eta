from __future__ import annotations

from datetime import date
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_pdf(entries: list[dict], start: date, end: date) -> bytes:
    output = BytesIO()
    document = SimpleDocTemplate(
        output, pagesize=letter, rightMargin=0.65 * inch, leftMargin=0.65 * inch,
        topMargin=0.6 * inch, bottomMargin=0.6 * inch,
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Nourish AI · Nutrition report", styles["Title"]),
        Paragraph(f"{start.strftime('%B %d, %Y')} – {end.strftime('%B %d, %Y')}", styles["Normal"]),
        Spacer(1, 16),
    ]
    totals = {
        key: sum(float(item[key]) for item in entries)
        for key in ("calories", "protein", "carbs", "fat", "fiber")
    }
    story.append(Paragraph("Period summary", styles["Heading2"]))
    summary = [
        ["Calories", "Protein", "Carbohydrates", "Fat", "Fiber"],
        [f"{totals['calories']:.0f} kcal", f"{totals['protein']:.1f} g",
         f"{totals['carbs']:.1f} g", f"{totals['fat']:.1f} g", f"{totals['fiber']:.1f} g"],
    ]
    table = Table(summary, colWidths=[1.35 * inch] * 5)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174C3C")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#DDEBE1")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D8E1D9")),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.extend([table, Spacer(1, 18), Paragraph("Food log", styles["Heading2"])])
    rows = [["Date", "Meal", "Food", "Serving", "Calories"]]
    for item in entries:
        rows.append([
            item["created_at"][:10], item["meal"], item["food_name"].replace("_", " ").title(),
            f"{item['serving_g']:.0f} g", f"{item['calories']:.0f} kcal",
        ])
    if len(rows) == 1:
        rows.append(["—", "—", "No food logged for this period", "—", "—"])
    details = Table(rows, colWidths=[1.05 * inch, 0.85 * inch, 2.45 * inch, 0.8 * inch, 1.0 * inch], repeatRows=1)
    details.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174C3C")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6F1")]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8E1D9")),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.extend([details, Spacer(1, 14), Paragraph(
        "Nutrition figures are approximate reference estimates. Actual values depend on ingredients, preparation, and serving size. Not medical advice.",
        styles["Italic"],
    )])
    document.build(story)
    return output.getvalue()
