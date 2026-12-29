"""PDF exports (ReportLab): the research report and a dashboard snapshot."""
import io
import os
import re
from datetime import date
from xml.sax.saxutils import escape

from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import CondPageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from components import level, level_counts
from styles import LEVELS

NAVY, ACCENT = colors.HexColor("#1E2521"), colors.HexColor("#1F4D3A")  # ink, forest
GREY, LINE = colors.HexColor("#5F675F"), colors.HexColor("#E3DDCF")
PRINT_LEVELS = {"High": "#C62828", "Medium": "#B26A00", "Low": "#2E7D32", "Unrated": "#5F675F"}


def _fonts():
    """Use a Unicode font when one exists, so symbols such as the rupee sign print."""
    win = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    mac = "/System/Library/Fonts/Supplemental"
    linux = "/usr/share/fonts/truetype/dejavu"
    for regular, bold in ((f"{win}\\arial.ttf", f"{win}\\arialbd.ttf"),
                          (f"{mac}/Arial.ttf", f"{mac}/Arial Bold.ttf"),
                          (f"{linux}/DejaVuSans.ttf", f"{linux}/DejaVuSans-Bold.ttf")):
        if os.path.exists(regular) and os.path.exists(bold):
            pdfmetrics.registerFont(TTFont("IF", regular))
            pdfmetrics.registerFont(TTFont("IF-Bold", bold))
            pdfmetrics.registerFontFamily("IF", normal="IF", bold="IF-Bold", italic="IF", boldItalic="IF-Bold")
            return "IF", "IF-Bold", pdfmetrics.getFont("IF").face.charToGlyph
    return "Helvetica", "Helvetica-Bold", None


FONT, BOLD, GLYPHS = _fonts()


def _style(name, size, **kw):
    kw.setdefault("fontName", FONT)
    kw.setdefault("leading", size * 1.45)
    kw.setdefault("textColor", NAVY)
    return ParagraphStyle(name, fontSize=size, **kw)


BODY = _style("body", 10.5, spaceAfter=5)
CELL = _style("cell", 9, leading=12.5)
H1 = _style("h1", 14, fontName=BOLD, textColor=ACCENT, spaceBefore=12, spaceAfter=6, keepWithNext=1)
H2 = _style("h2", 11.5, fontName=BOLD, spaceBefore=8, spaceAfter=4, keepWithNext=1)
TITLE = _style("title", 20, fontName=BOLD, spaceAfter=4)
META = _style("meta", 9, textColor=GREY, spaceAfter=10)
BULLET = _style("bullet", 10.5, leftIndent=16, bulletIndent=4, spaceAfter=3)


def _clean(text) -> str:
    text = str(text if text is not None else "")
    text = re.sub(r"<br\s*/?>", " ", text)
    for old, new in (("\u2011", "-"), ("\u202f", " "), ("\u2009", " "), ("\u2192", "->")):
        text = text.replace(old, new)
    if GLYPHS is None:  # Built-in fonts cover Latin-1-like text only.
        text = text.replace("\u20b9", "Rs ").encode("cp1252", "replace").decode("cp1252")
    else:
        text = "".join(c if c in "\n\t" or ord(c) in GLYPHS else "?" for c in text)
    return text


def _inline(text) -> str:
    """Escape, then turn Markdown bold, italic, code and links into ReportLab markup."""
    text = escape(_clean(text))
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    parts = re.split(r"\*\*(.+?)\*\*", text)
    parts = [re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", p) for p in parts]
    return "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))


def _p(text, style=BODY, **kw):
    try:
        return Paragraph(_inline(text), style, **kw)
    except ValueError:  # Unbalanced markup: fall back to plain text.
        return Paragraph(escape(_clean(text)), style, **kw)


def _table(rows, width, widths=None):
    columns = max(len(r) for r in rows)
    data = [[c if isinstance(c, Paragraph) else _p(c, CELL) for c in r] + [""] * (columns - len(r)) for r in rows]
    table = Table(data, colWidths=widths or [width / columns] * columns, repeatRows=1, splitInRow=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F3EFE3")), ("GRID", (0, 0), (-1, -1), .6, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return table


def _markdown(text, width):
    story, rows = [], []

    def flush():
        if rows:
            story.extend([_table(rows, width), Spacer(1, 8)])
            rows.clear()

    for line in str(text or "").splitlines():
        s = line.strip()
        if s.startswith("|"):
            if not re.fullmatch(r"[|\s:\-]+", s):
                rows.append([c.strip() for c in s.strip("|").split("|")])
            continue
        flush()
        if not s or re.fullmatch(r"[-*_]{3,}|```.*", s):
            continue
        heading = re.match(r"(#{1,6})\s+(.*)", s)
        bullet = re.match(r"([-*+\u2022]|\d+[.)])\s+(.*)", s)
        if heading:
            story.append(_p(heading[2], H1 if len(heading[1]) == 1 else H2))
        elif bullet:
            indent = 16 + 14 * min((len(line) - len(line.lstrip())) // 2, 2)
            style = ParagraphStyle("b", parent=BULLET, leftIndent=indent, bulletIndent=indent - 12)
            mark = bullet[1] if bullet[1][0].isdigit() else "\u2022"
            story.append(_p(bullet[2], style, bulletText=mark))
        else:
            story.append(_p(s))
    flush()
    return story


def _build(story_fn, kind, title, topic) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, title=_clean(title), author="IntelFlow",
                            leftMargin=48, rightMargin=48, topMargin=60, bottomMargin=48)

    def frame(canvas, d):
        w, h = A4
        canvas.saveState()
        canvas.setFillColor(ACCENT)
        canvas.rect(0, h - 32, w, 32, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont(BOLD, 11)
        canvas.drawString(48, h - 21, "IntelFlow")
        canvas.setFont(FONT, 8.5)
        canvas.drawRightString(w - 48, h - 20, kind)
        canvas.setFillColor(GREY)
        canvas.drawString(48, 24, "AI-generated research. Verify important claims before acting.")
        canvas.drawRightString(w - 48, 24, f"Page {d.page}")
        canvas.restoreState()

    head = [_p(title, TITLE), _p(f"Research topic: {topic}  |  Generated {date.today():%d %B %Y}", META)]
    doc.build(head + story_fn(doc.width), onFirstPage=frame, onLaterPages=frame)
    return buffer.getvalue()


def report_pdf(topic: str, title: str, report: str) -> bytes:
    return _build(lambda width: _markdown(report, width), "Research Report", title, topic)


def _bar_chart(counts, width):
    drawing = Drawing(width, 18 * len(counts) + 4)
    top = max(counts.values())
    for i, (name, value) in enumerate(counts.items()):
        y = 18 * (len(counts) - 1 - i) + 5
        length = (width - 110) * value / top
        drawing.add(String(0, y + 2, name, fontName=FONT, fontSize=9, fillColor=NAVY))
        drawing.add(Rect(60, y, length, 11, fillColor=colors.HexColor(PRINT_LEVELS[name]), strokeColor=None))
        drawing.add(String(66 + length, y + 2, str(value), fontName=BOLD, fontSize=9, fillColor=NAVY))
    return drawing


def dashboard_pdf(topic: str, data: dict) -> bytes:
    """`data` must already be passed through components.normalise."""

    def story(width):
        kpis = [("Key insights", "key_insights"), ("Opportunities", "market_opportunities"),
                ("Competitors", "competitor_insights"), ("Risks", "risk_overview")]
        out = [_table([[label for label, _ in kpis],
                       [_p(str(len(data[key])), TITLE) for _, key in kpis]], width)]

        def heading(text):
            out.extend([CondPageBreak(110), _p(text, H1)])

        def rated(value):
            name = level(value)
            return Paragraph(f'<font color="{PRINT_LEVELS[name]}"><b>{name}</b></font>', CELL)

        def block(text, columns, rows, shares):
            if rows:
                heading(text)
                out.append(_table([columns] + rows, width, [width * s for s in shares]))

        if data["executive_summary"]:
            heading("Executive Summary")
            out.append(_p(data["executive_summary"]))
        for label, key, field in (("Insight importance", "key_insights", "importance"),
                                  ("Risk severity", "risk_overview", "severity")):
            counts = level_counts(data[key], field)
            if counts:
                heading(label)
                out.append(_bar_chart(counts, width))

        def pairs(key, name_key):
            return [[i.get(name_key, ""), i.get("description", "")] for i in data[key]]

        block("Key Insights", ["Insight", "Detail", "Importance"],
              [[i.get("title", ""), i.get("description", ""), rated(i.get("importance"))] for i in data["key_insights"]],
              (.27, .57, .16))
        block("Market Opportunities", ["Opportunity", "Detail"], pairs("market_opportunities", "name"), (.3, .7))
        block("Competitive Intelligence", ["Competitor", "Strengths", "Weaknesses"],
              [[i.get("name", ""), i.get("strength", ""), i.get("weakness", "")] for i in data["competitor_insights"]],
              (.24, .38, .38))
        block("Customer Intelligence", ["Insight", "Detail"], pairs("customer_insights", "title"), (.3, .7))
        block("Risk Assessment", ["Risk", "Severity", "Mitigation"],
              [[i.get("risk", ""), rated(i.get("severity")), i.get("mitigation", "")] for i in data["risk_overview"]],
              (.3, .15, .55))
        block("Strategic Recommendations", ["#", "Recommendation", "Action"],
              [[str(n), i.get("title", ""), i.get("description", "")]
               for n, i in enumerate(data["strategic_recommendations"], 1)], (.07, .28, .65))
        return out

    return _build(story, "Intelligence Dashboard", data["dashboard_title"] or "Research Dashboard", topic)
