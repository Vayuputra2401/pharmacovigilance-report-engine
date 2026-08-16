"""
Rendering and export.

`export` is the gate: it refuses to write a report file unless every section has passed grounding
and been approved by a reviewer. Formats that need an optional dependency are skipped with a
warning rather than failing the run.
"""

from __future__ import annotations

import logging
import os
from typing import TYPE_CHECKING, Dict, Iterable, List

from pader.render.markdown import assemble, write_markdown
from pader.render.trace import EvidenceTrace

if TYPE_CHECKING:                                     # pragma: no cover
    from pader.generation.pipeline import ReportPipeline

log = logging.getLogger(__name__)

FORMATS = ("md", "html", "docx", "pdf")


class ExportBlocked(RuntimeError):
    """Raised when export is attempted on a report that has not cleared both gates."""


def _slug(pipeline: "ReportPipeline") -> str:
    product = str(pipeline.product.get("product_name", "report")).strip().replace(" ", "_")
    dataset = os.path.splitext(os.path.basename(pipeline.dataset_path))[0]
    return f"{pipeline.config.report_type}_{product}_{dataset}"


def export(
    pipeline: "ReportPipeline",
    output_dir: str,
    formats: Iterable[str] = FORMATS,
    force: bool = False,
    trace: bool = True,
) -> Dict[str, str]:
    """
    Write the report in the requested formats.

    Refuses unless every section is grounded and approved. `force` is available for inspecting a
    failing draft and stamps the filename with `DRAFT-NOT-FOR-SUBMISSION` so a blocked draft cannot
    be mistaken for a cleared report.
    """
    blocked = pipeline.blocked_sections()
    pending = pipeline.pending_sections()

    if (blocked or pending) and not force:
        detail: List[str] = []
        if blocked:
            detail.append(f"failed grounding: {', '.join(blocked)}")
        if pending:
            detail.append(f"awaiting review: {', '.join(pending)}")
        raise ExportBlocked(
            "Export refused — " + "; ".join(detail) + ". "
            "Approve the sections in the review app, or re-run with --force to write a "
            "clearly-marked draft."
        )

    os.makedirs(output_dir, exist_ok=True)
    stem = _slug(pipeline) + ("_DRAFT-NOT-FOR-SUBMISSION" if (blocked or pending) else "")
    document = assemble(pipeline, trace=trace)

    if blocked or pending:
        document = (
            "> **DRAFT — NOT FOR SUBMISSION.** This document was exported with `--force` while "
            f"{len(blocked)} section(s) failed grounding and {len(pending)} awaited review.\n\n"
            + document
        )

    written: Dict[str, str] = {}
    title = f"{pipeline.config.full_name} — {pipeline.product.get('product_name', '')}".strip(" —")

    for fmt in formats:
        path = os.path.join(output_dir, f"{stem}.{fmt}")
        try:
            if fmt == "md":
                write_markdown(document, path)
            elif fmt == "html":
                from pader.render.html import write_html
                write_html(document, path, title=title)
            elif fmt == "docx":
                from pader.render.docx import write_docx
                write_docx(document, path)
            elif fmt == "pdf":
                from pader.render.pdf import write_pdf
                write_pdf(document, path, title=title)
            else:
                log.warning("Unknown format '%s' — skipped.", fmt)
                continue
            written[fmt] = path
        except ImportError as exc:
            log.warning("Format '%s' skipped — missing dependency: %s", fmt, exc)

    return written


__all__ = ["FORMATS", "ExportBlocked", "EvidenceTrace", "assemble", "export", "write_markdown"]
