"""
Report metrics.

At one report a human reads the output. At a thousand, nobody does — so correctness has to be
expressed as gates that fail loudly rather than scores that look reassuring.

Deliberately absent: BLEU and ROUGE against reference templates. Overlap with a fixed reference
measures the wrong thing — it rewards a report that mimics the template and penalises a *correct*
report on a dataset the template was not written for. The previous version of this system scored
well on both while carrying figures from the wrong drug.

Gates (hard, fail the report):
  unresolved_numerals        a figure with no support in the evidence
  forbidden_assertions       a claim the data cannot support
  empty_sections             a section that generated nothing
  metadata_fabrication       an identifier asserted that configuration marked as absent

Signals (soft, flag for sampling):
  evidence_utilisation       share of supplied analyses the section actually drew on
  numeral_density            figures per section — near zero suggests evidence was ignored
  fallback_rate              sections produced by the deterministic renderer
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Dict, List

from pader.config.settings import NOT_SUPPLIED

if TYPE_CHECKING:                                     # pragma: no cover
    from pader.generation.pipeline import ReportPipeline


@dataclass
class Gate:
    name: str
    passed: bool
    detail: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return {"gate": self.name, "passed": self.passed, "detail": self.detail}


@dataclass
class RunMetrics:
    """Everything measurable about one generated report."""
    dataset: str
    report_type: str
    analysis_sha256: str
    gates: List[Gate] = field(default_factory=list)
    signals: Dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return all(gate.passed for gate in self.gates)

    @property
    def failures(self) -> List[Gate]:
        return [gate for gate in self.gates if not gate.passed]

    def as_dict(self) -> Dict[str, Any]:
        return {
            "dataset": self.dataset,
            "report_type": self.report_type,
            "analysis_sha256": self.analysis_sha256,
            "passed": self.passed,
            "gates": [g.as_dict() for g in self.gates],
            "signals": self.signals,
        }


def _evidence_utilisation(pipeline: "ReportPipeline") -> Dict[str, float]:
    """
    Per section, the share of supplied analyses that at least one resolved figure came from.

    A section handed four analyses that cites figures from one has either chosen well or ignored
    its evidence. The metric cannot tell which, which is exactly why it is a sampling signal and
    not a gate.
    """
    utilisation: Dict[str, float] = {}

    for section_id, section in pipeline.sections.items():
        supplied = set(pipeline.config.section(section_id).requires_analysis)
        if not supplied or not section.grounding:
            continue
        used = {
            path.split(".")[0].split("#")[0]
            for claim in section.grounding.claims if claim.supported
            for path in claim.resolution.paths
        }
        utilisation[section_id] = round(len(used & supplied) / len(supplied) * 100, 1)

    return utilisation


def evaluate_run(pipeline: "ReportPipeline") -> RunMetrics:
    """Compute gates and signals for one completed pipeline run."""
    import os

    verdict = pipeline.grounding_summary()
    sections = pipeline.sections

    unresolved = [
        f"{sid}:{claim.numeral}"
        for sid, section in sections.items() if section.grounding
        for claim in section.grounding.unsupported
    ]
    violations = [
        f"{sid}:{violation.code}"
        for sid, section in sections.items() if section.grounding
        for violation in section.grounding.violations
    ]
    empty = [sid for sid, section in sections.items() if not section.text.strip()]

    # A field configuration marks absent must not be asserted anywhere in the narrative.
    absent_fields = [
        key for key, value in pipeline.product.items()
        if value == NOT_SUPPLIED and key.endswith(("number", "holder", "date"))
    ]
    fabricated = [
        f"{sid}:{key}"
        for key in absent_fields
        for sid, section in sections.items()
        if key.replace("_", " ") in section.text.lower()
        and NOT_SUPPLIED.lower() not in section.text.lower()
    ]

    utilisation = _evidence_utilisation(pipeline)
    fell_back = [sid for sid, section in sections.items() if section.fell_back]

    return RunMetrics(
        dataset=os.path.basename(pipeline.dataset_path),
        report_type=pipeline.config.report_type,
        analysis_sha256=pipeline.packet.provenance.analysis_sha256,
        gates=[
            Gate("unresolved_numerals", not unresolved,
                 f"{len(unresolved)} unsupported: {unresolved[:5]}" if unresolved else "none"),
            Gate("forbidden_assertions", not violations,
                 f"{len(violations)}: {violations[:5]}" if violations else "none"),
            Gate("empty_sections", not empty, ", ".join(empty) or "none"),
            Gate("metadata_fabrication", not fabricated, ", ".join(fabricated) or "none"),
        ],
        signals={
            "sections": len(sections),
            "numerals_total": verdict.get("numerals_total", 0),
            "numerals_resolved": verdict.get("numerals_resolved", 0),
            "numeral_density": round(
                verdict.get("numerals_total", 0) / max(len(sections), 1), 1),
            "evidence_utilisation_pct": utilisation,
            "mean_evidence_utilisation_pct": round(
                sum(utilisation.values()) / len(utilisation), 1) if utilisation else 0.0,
            "fallback_sections": fell_back,
            "fallback_rate_pct": round(len(fell_back) / max(len(sections), 1) * 100, 1),
        },
    )


def aggregate(runs: List[RunMetrics]) -> Dict[str, Any]:
    """Fleet-level view. This is the shape that scales to a thousand reports."""
    if not runs:
        return {"runs": 0}

    by_gate: Dict[str, int] = {}
    for run in runs:
        for gate in run.gates:
            by_gate.setdefault(gate.name, 0)
            by_gate[gate.name] += 0 if gate.passed else 1

    passing = [r for r in runs if r.passed]

    return {
        "runs": len(runs),
        "passed": len(passing),
        "pass_rate_pct": round(len(passing) / len(runs) * 100, 1),
        "failures_by_gate": by_gate,
        "failing_runs": [
            {"dataset": r.dataset, "report_type": r.report_type,
             "failed": [g.name for g in r.failures]}
            for r in runs if not r.passed
        ],
        "mean_numeral_density": round(
            sum(r.signals.get("numeral_density", 0) for r in runs) / len(runs), 1),
        "mean_evidence_utilisation_pct": round(
            sum(r.signals.get("mean_evidence_utilisation_pct", 0) for r in runs) / len(runs), 1),
        "mean_fallback_rate_pct": round(
            sum(r.signals.get("fallback_rate_pct", 0) for r in runs) / len(runs), 1),
    }
