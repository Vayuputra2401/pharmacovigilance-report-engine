"""
Deterministic renderer.

Used when no model is configured, when generation fails, and as the reference implementation for
what "grounded" means: this provider can only emit values that are present in the scoped packet,
because it renders that packet directly.

It is report-type agnostic — it walks whatever analyses the section asked for and renders scalars
as prose and mappings as tables. That is why it works unchanged for PADER and PSUR, and why it
needs no per-section templates to maintain.

Deliberately, it contains no fallback constants. If the packet lacks a figure, the output says so.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

from pader.llm.base import GenerationResult, LLMProvider

_ANNOTATION = {"_note", "_unit", "_soc_available"}
_MAX_TABLE_ROWS = 15


def _humanise(key: str) -> str:
    """Field name to label. '15day' carries a hyphen so it reads as the regulatory term."""
    return re.sub(r"\b(\d+)day\b", r"\1-day", key.replace("_", " ").strip()).capitalize()


def _fmt(value: Any) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:,.1f}".rstrip("0").rstrip(".")
    if value is None or value == "":
        return "not supplied"
    return str(value)


def _table(title: str, mapping: Dict[str, Any]) -> List[str]:
    rows = list(mapping.items())[:_MAX_TABLE_ROWS]
    lines = [f"**{title}**", "", "| Item | Value |", "| --- | --- |"]
    lines += [f"| {_humanise(str(k))} | {_fmt(v)} |" for k, v in rows]
    if len(mapping) > _MAX_TABLE_ROWS:
        lines.append(f"| … | {len(mapping) - _MAX_TABLE_ROWS:,} further entries not shown |")
    lines.append("")
    return lines


def _listing(title: str, records: List[Dict[str, Any]]) -> List[str]:
    if not records:
        return []
    columns = list(records[0].keys())
    lines = [
        f"**{title}**", "",
        "| " + " | ".join(_humanise(c) for c in columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    lines += [
        "| " + " | ".join(_fmt(record.get(c)) for c in columns) + " |"
        for record in records[:_MAX_TABLE_ROWS]
    ]
    lines.append("")
    return lines


def _render_analysis(name: str, payload: Any) -> List[str]:
    if not isinstance(payload, dict):
        return [f"- {_humanise(name)}: {_fmt(payload)}", ""]

    lines: List[str] = []
    scalars: Dict[str, Any] = {}

    for key, value in payload.items():
        if key in _ANNOTATION:
            continue
        if isinstance(value, dict):
            if value:
                lines += _table(_humanise(key), value)
        elif isinstance(value, list):
            if value and isinstance(value[0], dict):
                lines += _listing(_humanise(key), value)
            elif value:
                lines += [f"**{_humanise(key)}**: " + ", ".join(_fmt(v) for v in value), ""]
        else:
            scalars[key] = value

    if scalars:
        lines = [
            "; ".join(f"{_humanise(k)}: {_fmt(v)}" for k, v in scalars.items()) + ".",
            "",
        ] + lines

    for annotation in ("_unit", "_note"):
        if payload.get(annotation):
            label = "Counting unit" if annotation == "_unit" else "Note"
            lines.append(f"*{label}: {payload[annotation]}*")
            lines.append("")

    return lines


class OfflineProvider(LLMProvider):
    """Renders the scoped packet directly. Every figure it emits is in that packet by construction."""

    name = "offline"
    model = "deterministic-renderer"

    def generate(self, task: str, system_instruction: str, evidence: Dict[str, Any]) -> GenerationResult:
        body: List[str] = [
            "*This section was produced by the deterministic renderer, not a language model. "
            "It presents the section's evidence packet without interpretation.*",
            "",
        ]

        for name, payload in evidence.items():
            body.append(f"### {_humanise(name)}")
            body.append("")
            body.extend(_render_analysis(name, payload))

        if len(body) <= 2:
            body.append("_No evidence was scoped to this section._")

        return GenerationResult(
            text="\n".join(body).rstrip() + "\n",
            provider=self.name,
            model=self.model,
        )
