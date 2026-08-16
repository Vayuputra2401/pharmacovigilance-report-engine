"""PDF rendering via ReportLab. Markdown pipe tables become flowable tables."""

from __future__ import annotations

import os
import re
from typing import List

_TABLE_RULE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_MARKER = re.compile(r"\[\^(\w+)\]")


def _inline(text: str) -> str:
    """Markdown emphasis to ReportLab's mini-HTML, with XML escaping."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = _MARKER.sub(r' <font size="6" color="#1E3A8A">[\1]</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', text)
    return text


def write_pdf(markdown_text: str, output_path: str, title: str = "Periodic Safety Report") -> str:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_JUSTIFY
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    styles = getSampleStyleSheet()
    accent = colors.HexColor("#1E3A8A")
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=9.5, leading=13.5,
                          alignment=TA_JUSTIFY, spaceAfter=6)
    quote = ParagraphStyle("Quote", parent=body, fontSize=8.5, leading=11,
                           textColor=colors.HexColor("#4B5563"), leftIndent=8, spaceAfter=8)
    cell = ParagraphStyle("Cell", parent=body, fontSize=7.6, leading=9.6, alignment=0, spaceAfter=0)
    head_cell = ParagraphStyle("HeadCell", parent=cell, textColor=colors.white, fontName="Helvetica-Bold")
    headings = {
        1: ParagraphStyle("H1", parent=styles["Heading1"], fontSize=17, textColor=accent, spaceAfter=10),
        2: ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, textColor=accent, spaceBefore=14),
        3: ParagraphStyle("H3", parent=styles["Heading3"], fontSize=11, spaceBefore=10),
        4: ParagraphStyle("H4", parent=styles["Heading4"], fontSize=10, spaceBefore=8),
    }

    story: List = []
    lines = markdown_text.splitlines()
    i = 0

    while i < len(lines):
        stripped = lines[i].strip()

        if not stripped or stripped.startswith("<!--"):
            i += 1
            continue

        if stripped.startswith("|"):
            rows: List[List[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not _TABLE_RULE.match(lines[i]):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if rows:
                width = max(len(r) for r in rows)
                data = [
                    [Paragraph(_inline(r[c]) if c < len(r) else "", head_cell if n == 0 else cell)
                     for c in range(width)]
                    for n, r in enumerate(rows)
                ]
                table = Table(data, repeatRows=1, hAlign="LEFT",
                              colWidths=[(170 * mm) / width] * width)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), accent),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                     [colors.white, colors.HexColor("#F5F7FA")]),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]))
                story += [table, Spacer(1, 8)]
            continue

        if stripped in {"---", "***"}:
            story += [Spacer(1, 4),
                      HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#CBD5E1")),
                      Spacer(1, 8)]
            i += 1
            continue

        if stripped.startswith("#"):
            level = min(len(stripped) - len(stripped.lstrip("#")), 4)
            if level == 2 and story:
                story.append(PageBreak())
            story.append(Paragraph(_inline(stripped[level:].strip()), headings[level]))
            i += 1
            continue

        if stripped.startswith(">"):
            story.append(Paragraph(_inline(stripped.lstrip("> ")), quote))
            i += 1
            continue

        if stripped.startswith(("- ", "* ", "+ ")):
            story.append(Paragraph("• " + _inline(stripped[2:]), body))
            i += 1
            continue

        story.append(Paragraph(_inline(stripped), body))
        i += 1

    SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
        title=title,
    ).build(story)
    return output_path
