from datetime import datetime
from urllib.parse import urlparse
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether


def safe_text(value):
    if value is None:
        return "N/A"
    if isinstance(value, (dict, list, tuple)):
        value = str(value)
    return escape(str(value))


def get_performance_value(performance, keys, default="N/A"):
    if not isinstance(performance, dict):
        return default
    for key in keys:
        if performance.get(key) is not None:
            return performance[key]
    return default


def get_website_name(url, page_title=""):
    """Derive a readable website name from the scanned URL, with title fallback."""
    try:
        host = urlparse(url if str(url).startswith(("http://", "https://")) else "https://" + str(url)).hostname or ""
        host = host.lower().removeprefix("www.")
        if host:
            first = host.split(".")[0]
            if first in {"amazon", "amazonin"}:
                return "Amazon"
            return first.replace("-", " ").replace("_", " ").title()
    except Exception:
        pass
    if page_title:
        return str(page_title).strip()[:60]
    return "Website"



def add_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(15 * mm, 10 * mm, "Website Monitor AI | Scan Report")
    canvas.drawRightString(195 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def make_table(data, widths, header=True, font_size=8, padding=5):
    table = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7B7B7")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), padding),
        ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#222222")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]
    table.setStyle(TableStyle(commands))
    return table




def generate_pdf_report(results, filename):
    """Create a 2-page PDF report with dynamic website naming."""
    results = results if isinstance(results, dict) else {}
    website = results.get("website", {})
    website = website if isinstance(website, dict) else {}
    url = website.get("url", "N/A")
    page_title = website.get("title", "")
    site_name = get_website_name(url, page_title)



    doc = SimpleDocTemplate(
        filename, pagesize=A4,
        rightMargin=15 * mm, leftMargin=15 * mm,
        topMargin=13 * mm, bottomMargin=19 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ScanTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=19, leading=22, alignment=TA_CENTER, textColor=colors.HexColor("#222222"), spaceAfter=4)
    subtitle_style = ParagraphStyle("ScanSubtitle", parent=styles["Normal"], fontSize=9, leading=12, alignment=TA_CENTER, textColor=colors.HexColor("#555555"), spaceAfter=10)
    section_style = ParagraphStyle("ScanSection", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=colors.HexColor("#222222"), spaceBefore=7, spaceAfter=4)
    body_style = ParagraphStyle("ScanBody", parent=styles["BodyText"], fontSize=8.2, leading=10.2, alignment=TA_LEFT, spaceAfter=3, wordWrap="CJK")
    small_style = ParagraphStyle("ScanSmall", parent=body_style, fontSize=7.5, leading=9.2)

    story = []
    # PAGE 1: Summary — website name is the main heading; project name is subtitle.
    story.append(Paragraph(f"{safe_text(site_name)} Website Scan Report", title_style))
    story.append(Paragraph("Website Monitor AI", subtitle_style))
    story.append(Paragraph("Website Scan Summary", section_style))

    info_data = [
        ["Website Name", safe_text(site_name)],
        ["Website URL", safe_text(url)],
        ["Page Title", safe_text(page_title)],
        ["HTTP Status", safe_text(website.get("status_code"))],
        ["Links Found", safe_text(website.get("links_count"))],
        ["Images Found", safe_text(website.get("images_count"))],
        ["Headings Found", safe_text(website.get("headings_count"))],
        ["Report Generated", datetime.now().strftime("%d-%m-%Y %I:%M %p")],
    ]
    story.append(make_table(info_data, [42 * mm, 138 * mm], header=False, font_size=7.8, padding=4))

    performance = results.get("performance", {})
    perf_rows = [
        ["Metric", "Result"],
        ["Response Time", safe_text(get_performance_value(performance, ["response_time", "response_time_ms"]))],
        ["Page Size", safe_text(get_performance_value(performance, ["page_size", "page_size_kb", "content_size"]))],
        ["Performance Rating", safe_text(get_performance_value(performance, ["performance", "rating", "performance_rating"]))],
    ]
    story.append(Paragraph("Performance Overview", section_style))
    story.append(make_table(perf_rows, [90 * mm, 90 * mm], header=True, font_size=7.8, padding=4))

    story.append(Paragraph("HTML Change Detection", section_style))
    html_change = results.get("html_change", "No HTML change information available.")
    if isinstance(html_change, dict):
        html_change = html_change.get("message") or html_change.get("status") or str(html_change)
    story.append(Paragraph(safe_text(html_change), body_style))

    story.append(Spacer(1, 4))
    story.append(Paragraph("Automated checks provide indicators; results should be reviewed before making website changes.", small_style))

    # PAGE 2: Findings and recommendations
    story.append(PageBreak())
    story.append(Paragraph(f"{safe_text(site_name)} — Detailed Findings", title_style))
    story.append(Paragraph(safe_text(url), subtitle_style))
    story.append(Paragraph("Detected Issues and Priorities", section_style))

    priorities = results.get("priorities", [])
    issue_data = [["Issue", "Priority"]]
    if isinstance(priorities, list):
        for item in priorities:
            if isinstance(item, dict):
                issue = item.get("issue", "Unknown issue")
                priority = item.get("priority", "N/A")
            else:
                issue, priority = str(item), "N/A"
            issue_data.append([Paragraph(safe_text(issue), small_style), safe_text(priority)])
    if len(issue_data) == 1:
        issue_data.append(["No issues detected", "N/A"])
    story.append(make_table(issue_data, [145 * mm, 35 * mm], header=True, font_size=7.5, padding=3))

    story.append(Paragraph("AI Recommendations", section_style))
    recommendations = results.get("recommendations", [])
    if isinstance(recommendations, list) and recommendations:
        for i, item in enumerate(recommendations, 1):
            if isinstance(item, dict):
                issue = item.get("issue", "Unknown issue")
                solution = item.get("solution", item.get("recommendation", "No solution available."))
            else:
                issue, solution = str(item), "No recommendation details available."
            story.append(KeepTogether([
                Paragraph(f"<b>{i}. {safe_text(issue)}</b>", small_style),
                Paragraph(f"<b>Suggested solution:</b> {safe_text(solution)}", small_style),
                Spacer(1, 2),
            ]))
    else:
        story.append(Paragraph("No recommendations available. No matching issues were found.", body_style))

    story.append(Spacer(1, 4))
    story.append(Paragraph("Report generated by Website Monitor AI. Recommendations are suggestions and do not modify the scanned website.", small_style))


    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
