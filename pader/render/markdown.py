"""
Markdown assembly.

The assembled document carries its own audit trail: what produced it, which figures were verified,
which sections a human approved, and what the dataset could not answer. A regulatory artifact that
does not say how it was made is not reviewable.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Optional

from pader.config.settings import NOT_SUPPLIED
from pader.render.trace import EvidenceTrace

if TYPE_CHECKING:                                     # pragma: no cover
    from pader.generation.pipeline import ReportPipeline


def _metadata_block(pipeline: "ReportPipeline") -> list:
    product = pipeline.product
    stats = pipeline.packet.results.get("summary_stats", {})
    config = pipeline.config

    rows = [
        ("Report type", f"{config.full_name} ({config.report_type})"),
        ("Regulatory framework", config.regulatory_framework),
        ("Product", product.get("product_name", NOT_SUPPLIED)),
        ("Active substance", product.get("active_substance", NOT_SUPPLIED)),
        ("Application number", product.get("application_number", NOT_SUPPLIED)),
        ("Marketing authorisation holder", product.get("marketing_authorisation_holder", NOT_SUPPLIED)),
        ("Reporting interval", f"{stats.get('reporting_period_start', NOT_SUPPLIED)} to "
                               f"{stats.get('reporting_period_end', NOT_SUPPLIED)}"),
        ("Cases in interval", f"{stats.get('total_cases', 0):,}"),
        ("Source rows", f"{stats.get('total_rows', 0):,}"),
    ]

    lines = ["| Field | Value |", "| --- | --- |"]
    lines += [f"| {label} | {value} |" for label, value in rows]
    lines += [
        "",
        f"*Interval boundaries are the earliest and latest receipt dates observed in the dataset. "
        f"Fields shown as \"{NOT_SUPPLIED}\" are absent from both the dataset and the product "
        f"configuration and have not been inferred.*",
        "",
    ]
    return lines


def _provenance_block(pipeline: "ReportPipeline") -> list:
    p = pipeline.packet.provenance
    verdict = pipeline.grounding_summary()

    lines = [
        "## Report Provenance and Verification",
        "",
        "| Attribute | Value |",
        "| --- | --- |",
        f"| Source dataset | `{os.path.basename(p.dataset_path)}` |",
        f"| Dataset digest | `sha256:{p.dataset_sha256[:16]}` |",
        f"| Analysis digest | `sha256:{p.analysis_sha256[:16]}` |",
        f"| Report config | `{p.report_type}` v{p.config_version} |",
        f"| Prompt version | `{p.prompt_version}` |",
        f"| Generation provider | `{p.provider}` |",
        f"| Model | `{p.model}` |",
        f"| Generated | {p.generated_at} |",
        "",
        "**Grounding verdict**",
        "",
        "| Check | Result |",
        "| --- | --- |",
        f"| Overall status | **{verdict.get('status', 'n/a')}** |",
        f"| Numerals resolved to evidence | {verdict.get('numerals_resolved', 0)} of "
        f"{verdict.get('numerals_total', 0)} |",
        f"| Sections failing grounding | {len(verdict.get('failed_sections', [])) or 'none'} |",
        f"| Forbidden assertions detected | {verdict.get('violation_count', 0)} |",
        "",
        "Every numeral in the narrative below was extracted and resolved against the evidence "
        "packet supplied to the section that contains it. A numeral that cannot be resolved blocks "
        "its section from export; it is not reported as a percentage score.",
        "",
    ]

    if pipeline.validation.unavailable_analyses:
        lines += [
            "**Analyses unavailable for this dataset**",
            "",
            *(f"- {item}" for item in pipeline.validation.unavailable_analyses),
            "",
        ]

    # Report-level scope limitations are rendered here rather than relying on a section to state
    # them, so they appear whichever provider produced the prose.
    if pipeline.config.scope_exclusions:
        lines += [
            f"**Elements of a {pipeline.config.report_type} outside the scope of the supplied "
            "data**",
            "",
            *(f"- {item}" for item in pipeline.config.scope_exclusions),
            "",
            "These are limitations of the data available for this exercise, not findings.",
            "",
        ]

    fell_back = [s.id for s in pipeline.sections.values() if s.fell_back]
    if fell_back:
        lines += [
            f"**Note** — the following sections were produced by the deterministic renderer rather "
            f"than the configured model: {', '.join(fell_back)}.",
            "",
        ]

    return lines


def assemble(
    pipeline: "ReportPipeline",
    trace: bool = True,
    include_pending: bool = True,
) -> str:
    """
    Assemble the full report.

    `include_pending` renders sections that have not been approved, marked as such. The exporters
    refuse to write a file when anything is pending — this flag is for on-screen preview during
    review, not a way around the gate.
    """
    config = pipeline.config
    tracer = EvidenceTrace() if trace else None

    # `is not None`, not truthiness: an empty EvidenceTrace has len 0 and is therefore falsy,
    # which would skip registration and leave the trace permanently empty.
    if tracer is not None:
        for section in pipeline.sections.values():
            if section.grounding:
                tracer.register(section.id, section.grounding, pipeline.ledger_for(section.id))

    lines = [
        f"# {config.full_name}",
        "",
        *_metadata_block(pipeline),
        "---",
        "",
        *_provenance_block(pipeline),
        "---",
        "",
    ]

    for section_config in config.sections:
        section = pipeline.sections[section_config.id]

        if not section.text:
            if not include_pending:
                continue
            lines += [f"## {section.title}", "", "_Not generated._", "", "---", ""]
            continue

        if not section.exportable and not include_pending:
            continue

        body = section.text
        if tracer is not None and section.grounding:
            body = tracer.annotate(body, section.grounding)

        attribution = f"{section.provider}" + (
            f" · {section.model}" if section.provider not in {"offline", "human"} else ""
        )
        grounding = section.grounding.summary() if section.grounding else "not verified"

        lines += [
            f"## {section.title}",
            "",
            f"> **Status** {section.status_label()} · **Source** {attribution} · "
            f"**Grounding** {grounding}",
            "",
        ]
        if section.reviewer_note:
            lines += [f"> **Reviewer note** {section.reviewer_note}", ""]

        lines += [body.strip(), "", "---", ""]

    if tracer is not None and len(tracer):
        lines += [tracer.appendix(), ""]

    return "\n".join(lines)


def write_markdown(text: str, output_path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return output_path
