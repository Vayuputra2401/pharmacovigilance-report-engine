"""
Evidence tracing.

Every numeral the verifier resolved gets a stable fact ID. The ID is attached to the numeral in the
rendered prose as a footnote marker, and the appendix maps each ID back to the analysis path, the
value, and how it was derived.

This is the starter guide's stated principle for the case index — "a reviewer should be able to
trace aggregate information back to individual cases" — applied to every figure in the report
rather than only to the listing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from pader.evidence import FactLedger
from pader.grounding import GroundingReport, NumeralClaim


@dataclass
class TracedFact:
    fact_id: str
    numeral: str
    paths: List[str]
    kind: str
    explanation: str
    value: Any = None
    sections: List[str] = field(default_factory=list)


class EvidenceTrace:
    """Assigns fact IDs across a whole report and renders the traceability appendix."""

    def __init__(self) -> None:
        self._facts: Dict[str, TracedFact] = {}
        self._order: List[str] = []

    def _key(self, claim: NumeralClaim) -> str:
        return f"{claim.resolution.kind}:{'|'.join(claim.resolution.paths)}:{claim.numeral}"

    def register(self, section_id: str, report: GroundingReport, ledger: FactLedger) -> None:
        """Assign or reuse a fact ID for each supported numeral in a section."""
        for claim in report.claims:
            # Date components and declared constants are structural, not claims about the data.
            # Footnoting them turns "2024-12-27" into "2024[^F007]-12[^F008]-27[^F009]" and buries
            # the figures that actually matter.
            if not claim.supported or claim.resolution.kind in {"allowed-constant", "date-part"}:
                continue

            key = self._key(claim)
            if key not in self._facts:
                fact_id = f"F{len(self._order) + 1:03d}"
                self._facts[key] = TracedFact(
                    fact_id=fact_id,
                    numeral=claim.numeral,
                    paths=list(claim.resolution.paths),
                    kind=claim.resolution.kind,
                    explanation=claim.resolution.explanation,
                    value=ledger.value_at(claim.resolution.paths[0]) if claim.resolution.paths else None,
                )
                self._order.append(key)

            fact = self._facts[key]
            claim.fact_id = fact.fact_id
            if section_id not in fact.sections:
                fact.sections.append(section_id)

    def annotate(self, text: str, report: GroundingReport) -> str:
        """
        Insert footnote markers after each traced numeral.

        Table rows are left alone — a marker inside a cell breaks column alignment, and the table's
        figures are already reachable through the surrounding prose.
        """
        by_numeral: Dict[str, str] = {}
        for claim in report.claims:
            if claim.fact_id and claim.numeral not in by_numeral:
                by_numeral[claim.numeral] = claim.fact_id
        if not by_numeral:
            return text

        pattern = re.compile(
            r"(?<![\w.])(" + "|".join(re.escape(n) for n in
                                      sorted(by_numeral, key=len, reverse=True)) + r")(?![\w.])"
        )

        out: List[str] = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("|") or stripped.startswith("*Counting unit"):
                out.append(line)
                continue
            seen: set = set()

            def mark(match: re.Match) -> str:
                token = match.group(1)
                if token in seen:
                    return token
                seen.add(token)
                return f"{token}[^{by_numeral[token]}]"

            out.append(pattern.sub(mark, line))
        return "\n".join(out)

    def appendix(self) -> str:
        """Markdown appendix mapping every fact ID to its evidence path."""
        if not self._order:
            return ""

        lines = [
            "## Appendix A — Evidence Trace",
            "",
            "Every figure marked in the report above carries a fact identifier. Each identifier "
            "resolves to the analysis output that produced it, so any statement can be checked "
            "against the computed evidence, and from there against the source line listing by "
            "safety report identifier.",
            "",
            "| Fact | Value | Evidence path | Derivation | Cited in |",
            "| --- | --- | --- | --- | --- |",
        ]

        for key in self._order:
            fact = self._facts[key]
            paths = "<br>".join(f"`{p}`" for p in fact.paths) or "—"
            lines.append(
                f"| {fact.fact_id} | {fact.numeral} | {paths} | {fact.kind} | "
                f"{', '.join(fact.sections)} |"
            )

        lines += ["", "<!-- footnote definitions -->", ""]
        lines += [
            f"[^{self._facts[k].fact_id}]: `{self._facts[k].paths[0] if self._facts[k].paths else 'derived'}`"
            f" — {self._facts[k].explanation or self._facts[k].kind}"
            for k in self._order
        ]
        return "\n".join(lines)

    def as_dict(self) -> Dict[str, Any]:
        return {
            self._facts[k].fact_id: {
                "numeral": self._facts[k].numeral,
                "paths": self._facts[k].paths,
                "kind": self._facts[k].kind,
                "explanation": self._facts[k].explanation,
                "sections": self._facts[k].sections,
            }
            for k in self._order
        }

    def __len__(self) -> int:
        return len(self._order)
