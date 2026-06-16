"""ReportLab PDF export for outbreak cluster briefs. DEMO watermark on all pages."""

from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER

ALERT_COLORS_RL = {
    "ALERT":        colors.HexColor("#dc2626"),
    "WARNING":      colors.HexColor("#d97706"),
    "WATCH":        colors.HexColor("#ca8a04"),
    "NORMAL":       colors.HexColor("#16a34a"),
    "NOVEL_SIGNAL": colors.HexColor("#7c3aed"),
}


def generate_pdf(cluster: dict, reports: list[dict], brief: str) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        leftMargin=0.85*inch, rightMargin=0.85*inch,
        topMargin=0.9*inch, bottomMargin=0.9*inch,
    )
    styles = getSampleStyleSheet()
    alert_color = ALERT_COLORS_RL.get(cluster.get("alert_level", "NORMAL"), colors.black)

    title_style = ParagraphStyle("T", parent=styles["Heading1"], fontSize=17,
                                 textColor=colors.HexColor("#1e293b"), spaceAfter=3)
    subtitle_style = ParagraphStyle("ST", parent=styles["Normal"], fontSize=9,
                                    textColor=colors.HexColor("#64748b"), spaceAfter=10)
    section_style = ParagraphStyle("S", parent=styles["Heading2"], fontSize=11,
                                   textColor=colors.HexColor("#1e40af"), spaceBefore=12, spaceAfter=4)
    body_style = ParagraphStyle("B", parent=styles["Normal"], fontSize=9, leading=14,
                                textColor=colors.HexColor("#334155"), alignment=TA_JUSTIFY)
    warn_style = ParagraphStyle("W", parent=styles["Normal"], fontSize=8,
                                textColor=colors.HexColor("#dc2626"), spaceAfter=10)
    small_style = ParagraphStyle("Sm", parent=styles["Normal"], fontSize=7,
                                 textColor=colors.HexColor("#94a3b8"))

    story = []

    story.append(Paragraph(
        f"DURC Biosurveillance Intelligence Monitor: {cluster['pathogen']} — {cluster['region']}",
        title_style,
    ))
    alert_hex = alert_color.hexval() if hasattr(alert_color, "hexval") else "#000000"
    score_str = f"z={cluster['deviation_score']:.1f}" if cluster.get("deviation_score") is not None else "NOVEL SIGNAL"
    story.append(Paragraph(
        f"Alert Level: <b><font color=\"{alert_hex}\">{cluster.get('alert_level','NORMAL')}</font></b> ({score_str}) "
        f"· {cluster.get('report_count',0)} reports · Last seen: {(cluster.get('last_seen') or '')[:10]}",
        subtitle_style,
    ))
    story.append(Paragraph(
        "⚠ DEMO — All data from public sources (WHO DON, ProMED). Unclassified. Not for operational use.",
        warn_style,
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0")))

    # Report summary table
    story.append(Paragraph("Recent Outbreak Reports", section_style))
    tbl_data = [["Date", "Source", "Country", "Cases", "Deaths", "Severity"]]
    for r in reports[:8]:
        tbl_data.append([
            (r.get("published_at") or "")[:10],
            r.get("source", "").upper(),
            r.get("country", "")[:20],
            str(r["case_count"]) if r.get("case_count") is not None else "—",
            str(r["death_count"]) if r.get("death_count") is not None else "—",
            (r.get("severity") or "").upper(),
        ])
    tbl = Table(tbl_data, colWidths=[0.8*inch, 0.75*inch, 1.5*inch, 0.6*inch, 0.6*inch, 0.75*inch])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1e40af")),
        ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
        ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0), (-1,-1), 8),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f8fafc"), colors.white]),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ("PADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Sources: WHO Disease Outbreak News (who.int/emergencies/disease-outbreak-news) · "
        "ProMED (promedmail.org)", small_style,
    ))

    # Brief
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e2e8f0")))
    story.append(Paragraph("Early Warning Brief", section_style))
    for para in brief.split("\n\n"):
        para = para.strip()
        if not para:
            continue
        if para.isupper() or (len(para) < 40 and para == para.upper()):
            story.append(Paragraph(f"<b>{para}</b>", body_style))
        else:
            story.append(Paragraph(para, body_style))
        story.append(Spacer(1, 4))

    doc.build(story, onFirstPage=_watermark, onLaterPages=_watermark)
    return buf.getvalue()


def _watermark(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 52)
    canvas.setFillColor(colors.HexColor("#e2e8f0"))
    canvas.setFillAlpha(0.35)
    canvas.translate(4.25*inch, 5.5*inch)
    canvas.rotate(45)
    canvas.drawCentredString(0, 0, "DEMO")
    canvas.restoreState()
