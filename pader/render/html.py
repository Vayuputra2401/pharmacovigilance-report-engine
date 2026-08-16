"""
HTML rendering.

A small, dependency-free Markdown subset renderer covering what the report actually emits:
headings, pipe tables, blockquotes, lists, emphasis, inline code and footnote markers. The previous
implementation wrapped everything in paragraphs, which silently destroyed every table in the
document — so tables are handled first here, and there is a test that asserts they survive.
"""

from __future__ import annotations

import html as _html
import os
import re
from typing import List

_STYLE = """
:root {
  --bg: #f6f7f9; --panel: #ffffff; --ink: #16202c; --muted: #5b6a7d;
  --line: #dfe4ea; --accent: #1e3a8a; --pass: #166534; --pass-bg: #dcfce7;
  --fail: #9f1239; --fail-bg: #ffe4e6; --code: #f1f3f6;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0f141a; --panel: #161d26; --ink: #e6edf5; --muted: #9bacc0;
    --line: #2a3543; --accent: #93b4ff; --pass: #86efac; --pass-bg: #14361f;
    --fail: #fda4af; --fail-bg: #3f1420; --code: #1d2733;
  }
}
* { box-sizing: border-box; }
body { margin: 0; padding: 2rem 1rem; background: var(--bg); color: var(--ink);
  font: 16px/1.65 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
main { max-width: 60rem; margin: 0 auto; background: var(--panel); padding: 2.5rem;
  border: 1px solid var(--line); border-radius: 10px; }
h1 { font-size: 1.9rem; color: var(--accent); border-bottom: 2px solid var(--line);
  padding-bottom: .5rem; margin-top: 0; }
h2 { font-size: 1.35rem; margin-top: 2.5rem; border-bottom: 1px solid var(--line);
  padding-bottom: .35rem; }
h3 { font-size: 1.1rem; margin-top: 1.75rem; }
h4 { font-size: 1rem; color: var(--muted); }
table { border-collapse: collapse; width: 100%; margin: 1rem 0; font-size: .9rem; }
th, td { border: 1px solid var(--line); padding: .5rem .65rem; text-align: left;
  vertical-align: top; }
th { background: var(--accent); color: #fff; font-weight: 600; }
tbody tr:nth-child(even) { background: rgba(127,127,127,.06); }
.scroll { overflow-x: auto; }
blockquote { margin: 1rem 0; padding: .65rem 1rem; border-left: 3px solid var(--accent);
  background: rgba(127,127,127,.07); color: var(--muted); font-size: .9rem; }
code { background: var(--code); padding: .12em .4em; border-radius: 4px;
  font: .875em ui-monospace, SFMono-Regular, Menlo, monospace; }
hr { border: 0; border-top: 1px solid var(--line); margin: 2rem 0; }
sup a { text-decoration: none; color: var(--accent); font-size: .78em; }
.pass { color: var(--pass); background: var(--pass-bg); padding: .1em .5em; border-radius: 999px;
  font-size: .8em; font-weight: 600; }
.fail { color: var(--fail); background: var(--fail-bg); padding: .1em .5em; border-radius: 999px;
  font-size: .8em; font-weight: 600; }
"""

_FOOTNOTE_DEF = re.compile(r"^\[\^(\w+)\]:\s*(.*)$")


def _inline(text: str) -> str:
    text = _html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[\^(\w+)\]", r'<sup><a href="#\1" id="ref-\1">[\1]</a></sup>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = text.replace("&lt;br&gt;", "<br>")
    return text


def _cells(row: str) -> List[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def _status_badge(text: str) -> str:
    text = re.sub(r"\bGROUNDED\b", '<span class="pass">GROUNDED</span>', text)
    text = re.sub(r"\bBLOCKED\b", '<span class="fail">BLOCKED</span>', text)
    text = re.sub(r"\bPASS\b(?! )", '<span class="pass">PASS</span>', text)
    return re.sub(r"\bFAIL\b", '<span class="fail">FAIL</span>', text)


def markdown_to_html(md: str) -> str:
    lines = md.splitlines()
    out: List[str] = []
    i = 0
    paragraph: List[str] = []
    list_open = False

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            out.append(f"<p>{_inline(' '.join(paragraph))}</p>")
            paragraph = []

    def close_list() -> None:
        nonlocal list_open
        if list_open:
            out.append("</ul>")
            list_open = False

    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            flush_paragraph(); close_list(); i += 1; continue

        if stripped.startswith("<!--"):
            i += 1; continue

        if _FOOTNOTE_DEF.match(stripped):
            flush_paragraph(); close_list()
            fid, body = _FOOTNOTE_DEF.match(stripped).groups()
            out.append(
                f'<p id="{fid}" style="font-size:.82rem;color:var(--muted)">'
                f'<strong>[{fid}]</strong> {_inline(body)} '
                f'<a href="#ref-{fid}" style="text-decoration:none">↩</a></p>'
            )
            i += 1; continue

        # Pipe table — handled before paragraphs so tables are never swallowed.
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            flush_paragraph(); close_list()
            header = _cells(stripped)
            i += 2
            body: List[List[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                body.append(_cells(lines[i]))
                i += 1
            head_html = "".join(f"<th>{_inline(c)}</th>" for c in header)
            rows_html = "".join(
                "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in row) + "</tr>" for row in body
            )
            out.append(
                f'<div class="scroll"><table><thead><tr>{head_html}</tr></thead>'
                f"<tbody>{rows_html}</tbody></table></div>"
            )
            continue

        if stripped.startswith("#"):
            flush_paragraph(); close_list()
            level = len(stripped) - len(stripped.lstrip("#"))
            out.append(f"<h{level}>{_inline(stripped[level:].strip())}</h{level}>")
            i += 1; continue

        if stripped.startswith(">"):
            flush_paragraph(); close_list()
            quote: List[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote>{_status_badge(_inline(' '.join(quote)))}</blockquote>")
            continue

        if stripped in {"---", "***", "___"}:
            flush_paragraph(); close_list()
            out.append("<hr>")
            i += 1; continue

        if stripped.startswith(("- ", "* ", "+ ")):
            flush_paragraph()
            if not list_open:
                out.append("<ul>"); list_open = True
            out.append(f"<li>{_inline(stripped[2:])}</li>")
            i += 1; continue

        close_list()
        paragraph.append(stripped)
        i += 1

    flush_paragraph(); close_list()
    return "\n".join(out)


def write_html(markdown_text: str, output_path: str, title: str = "Periodic Safety Report") -> str:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    document = (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{_html.escape(title)}</title>\n<style>{_STYLE}</style>\n"
        "</head>\n<body>\n<main>\n"
        f"{markdown_to_html(markdown_text)}\n"
        "</main>\n</body>\n</html>\n"
    )
    with open(output_path, "w", encoding="utf-8") as handle:
        handle.write(document)
    return output_path
