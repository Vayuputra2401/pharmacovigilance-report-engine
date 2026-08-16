"""DOCX rendering. Markdown pipe tables become native Word tables."""

from __future__ import annotations

import os
import re
from typing import List

_TABLE_RULE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_FOOTNOTE_DEF = re.compile(r"^\[\^(\w+)\]:")
_MARKER = re.compile(r"\[\^(\w+)\]")


def _clean(text: str) -> str:
    """Strip Markdown emphasis and footnote markers for flowed Word text."""
    text = _MARKER.sub(r" [\1]", text)
    return text.replace("**", "").replace("`", "").strip()


def _add_table(doc, rows: List[List[str]]) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    if not rows:
        return
    width = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=width)
    table.style = "Table Grid"

    for r_idx, row in enumerate(rows):
        for c_idx in range(width):
            cell = table.cell(r_idx, c_idx)
            cell.text = _clean(row[c_idx]) if c_idx < len(row) else ""

            if r_idx == 0:
                shading = OxmlElement("w:shd")
                shading.set(qn("w:val"), "clear")
                shading.set(qn("w:fill"), "1E3A8A")
                cell._element.get_or_add_tcPr().append(shading)

            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(9)
                    if r_idx == 0:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def write_docx(markdown_text: str, output_path: str) -> str:
    from docx import Document

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    doc = Document()
    lines = markdown_text.splitlines()
    i = 0

    while i < len(lines):
        stripped = lines[i].strip()

        if not stripped or stripped.startswith("<!--") or stripped in {"---", "***"}:
            i += 1
            continue

        if stripped.startswith("|"):
            rows: List[List[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                if not _TABLE_RULE.match(lines[i]):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            _add_table(doc, rows)
            doc.add_paragraph()
            continue

        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            doc.add_heading(_clean(stripped[level:]), level=min(level, 4))
            i += 1
            continue

        if stripped.startswith(">"):
            paragraph = doc.add_paragraph(_clean(stripped.lstrip(">")))
            paragraph.style = "Intense Quote"
            i += 1
            continue

        if stripped.startswith(("- ", "* ", "+ ")) or _FOOTNOTE_DEF.match(stripped):
            doc.add_paragraph(_clean(stripped.lstrip("-*+ ")), style="List Bullet")
            i += 1
            continue

        doc.add_paragraph(_clean(stripped))
        i += 1

    doc.save(output_path)
    return output_path
