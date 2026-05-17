from pathlib import Path
from uuid import uuid4

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .analytics import build_project_analytics


def generate_project_pdf(project, report_folder):
    report_folder = Path(report_folder)
    report_folder.mkdir(parents=True, exist_ok=True)
    filename = f"progress_report_project_{project.id}_{uuid4().hex[:8]}.pdf"
    output = report_folder / filename

    doc = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Muted", parent=styles["BodyText"], textColor=colors.HexColor("#536273"), leading=14))
    styles.add(ParagraphStyle(name="Metric", parent=styles["Heading2"], textColor=colors.HexColor("#0f766e")))

    analytics = build_project_analytics(project)
    story = []
    story.append(Paragraph("Aerial Progress Monitoring Report", styles["Title"]))
    story.append(Paragraph(project.name, styles["Heading1"]))
    story.append(Paragraph(f"Location: {project.location}", styles["Muted"]))
    story.append(Paragraph(project.description or "No project description supplied.", styles["BodyText"]))
    story.append(Spacer(1, 0.18 * inch))

    stats = analytics["stats"]
    summary = [
        ["Metric", "Value"],
        ["Latest completion", f"{stats['latest_completion']}%"],
        ["Overall progress delta", f"{stats['overall_delta']}%"],
        ["Images uploaded", stats["total_images"]],
        ["Current status", stats["status"]],
        ["Remaining work", f"{stats['remaining_percent']}%"],
    ]
    story.append(_styled_table(summary, [2.2 * inch, 3.6 * inch]))
    story.append(Spacer(1, 0.2 * inch))

    chart_path = _make_trend_chart(project, analytics, report_folder)
    if chart_path:
        story.append(Paragraph("Completion Trend", styles["Heading2"]))
        story.append(Image(str(chart_path), width=6.2 * inch, height=3.0 * inch))
        story.append(Spacer(1, 0.18 * inch))

    story.append(Paragraph("Timeline Evidence", styles["Heading2"]))
    rows = [["Date", "Completion", "Description"]]
    for image in project.images:
        rows.append([image.capture_date.isoformat(), f"{image.completion_percent:.2f}%", image.description or "Aerial upload"])
    story.append(_styled_table(rows, [1.25 * inch, 1.25 * inch, 3.5 * inch]))

    if project.comparisons:
        story.append(PageBreak())
        story.append(Paragraph("Latest Change Detection Results", styles["Heading1"]))
        for comparison in project.comparisons[-3:]:
            story.append(
                Paragraph(
                    f"Comparison {comparison.id}: SSIM {comparison.ssim_score:.3f}, changed area {comparison.changed_area_percent:.2f}%, completion delta {comparison.completion_delta:.2f}%",
                    styles["BodyText"],
                )
            )
            if comparison.highlight_path:
                highlight = Path(report_folder).parent / "processed" / comparison.highlight_path
                if highlight.exists():
                    story.append(Image(str(highlight), width=6.2 * inch, height=3.0 * inch))
                    story.append(Spacer(1, 0.16 * inch))

    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Interpretation", styles["Heading2"]))
    story.append(
        Paragraph(
            "The report combines structural similarity, difference masking, contour analysis, and completion heuristics. Changed regions are highlighted for engineering review; the percentage values are decision-support indicators rather than certified quantity-survey measurements.",
            styles["BodyText"],
        )
    )

    doc.build(story)
    return filename, output


def _styled_table(rows, widths):
    table = Table(rows, colWidths=widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102a43")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def _make_trend_chart(project, analytics, report_folder):
    trend = analytics["trend"]
    if not trend:
        return None
    labels = [item["date"] for item in trend]
    values = [item["completion"] for item in trend]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(labels, values, color="#0f766e", linewidth=2.5, marker="o")
    ax.fill_between(labels, values, color="#99f6e4", alpha=0.35)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Completion (%)")
    ax.set_title("Construction completion trend")
    ax.grid(True, alpha=0.2)
    ax.tick_params(axis="x", labelrotation=25)
    fig.tight_layout()
    chart_path = Path(report_folder) / f"trend_project_{project.id}.png"
    fig.savefig(chart_path, dpi=160)
    plt.close(fig)
    return chart_path
