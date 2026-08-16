"""
Grounding verifier.

Extracts every numeral from generated prose, resolves each against the section's fact ledger, and
fails the section if any numeral is unsupported or any forbidden assertion is present.

This gate is designed to be *capable of failing*. `tests/test_grounding_redteam.py` injects known
corruptions and asserts they are all caught; if the verifier is ever weakened into always passing,
that suite goes red.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Pattern

from pader.evidence.ledger import FactLedger, Resolution
from pader.grounding.rules import RuleViolation, check_assertions

PASS, FAIL = "PASS", "FAIL"

# Sentence splitting that tolerates regulatory citations ("21 CFR 314.80.") and decimals.
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\[*#|])")
# Markdown scaffolding that carries no claims: table rules, bare separators.
_SKIP_LINE = re.compile(r"^\s*(\|[\s:|-]+\||-{3,}|={3,})\s*$")


@dataclass
class NumeralClaim:
    """One numeral in one sentence, and whether the evidence supports it."""
    numeral: str
    sentence: str
    resolution: Resolution
    fact_id: Optional[str] = None       # assigned by the tracer for footnoting

    @property
    def supported(self) -> bool:
        return self.resolution.supported

    def as_dict(self) -> Dict[str, Any]:
        return {
            "numeral": self.numeral,
            "sentence": self.sentence,
            "supported": self.supported,
            "kind": self.resolution.kind,
            "paths": self.resolution.paths,
            "explanation": self.resolution.explanation,
            "fact_id": self.fact_id,
        }


@dataclass
class GroundingReport:
    """Verdict for one generated section."""
    section_id: str
    claims: List[NumeralClaim] = field(default_factory=list)
    violations: List[RuleViolation] = field(default_factory=list)

    @property
    def unsupported(self) -> List[NumeralClaim]:
        return [c for c in self.claims if not c.supported]

    @property
    def passed(self) -> bool:
        return not self.unsupported and not self.violations

    @property
    def status(self) -> str:
        return PASS if self.passed else FAIL

    @property
    def resolved_count(self) -> int:
        return len(self.claims) - len(self.unsupported)

    @property
    def coverage(self) -> float:
        """Share of numerals resolved. 100.0 with zero numerals is vacuous, not virtuous."""
        return 100.0 if not self.claims else round(self.resolved_count / len(self.claims) * 100, 1)

    def summary(self) -> str:
        if not self.claims and not self.violations:
            return "PASS — no numeric claims in section"
        parts = [f"{self.status} — {self.resolved_count}/{len(self.claims)} numerals resolved"]
        if self.violations:
            parts.append(f"{len(self.violations)} forbidden assertion(s)")
        return " · ".join(parts)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "section_id": self.section_id,
            "status": self.status,
            "passed": self.passed,
            "numerals_total": len(self.claims),
            "numerals_resolved": self.resolved_count,
            "coverage_pct": self.coverage,
            "claims": [c.as_dict() for c in self.claims],
            "violations": [v.__dict__ for v in self.violations],
        }


def split_sentences(text: str) -> List[str]:
    """Split prose into sentences, treating each table row as its own unit."""
    units: List[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or _SKIP_LINE.match(stripped):
            continue
        if stripped.startswith("|"):
            units.append(stripped)
            continue
        units.extend(s.strip() for s in _SENTENCE_END.split(stripped) if s.strip())
    return units


def redact(text: str, patterns: Iterable[Pattern]) -> str:
    """
    Blank out regulatory citations and section numbering before numerals are extracted.

    "21 CFR 314.80(c)(2)" and "## 3. Summary Analysis" contain digits that say nothing about the
    data. Redacting the citation is safer than allow-listing the bare integers it contains, which
    would also excuse a genuinely fabricated figure that happened to be small.
    """
    for pattern in patterns:
        text = pattern.sub(" ", text)
    return text


def verify_section(
    section_id: str,
    text: str,
    ledger: FactLedger,
    citation_patterns: Iterable[Pattern] = (),
) -> GroundingReport:
    """Resolve every numeral in `text` against `ledger` and apply the assertion rules."""
    patterns = list(citation_patterns)

    # Assertion rules read the original prose; numerals are read from the redacted copy.
    claims = [
        NumeralClaim(numeral=token, sentence=sentence, resolution=ledger.resolve(token))
        for sentence in split_sentences(redact(text, patterns))
        for token in ledger.numerals(sentence)
    ]

    return GroundingReport(
        section_id=section_id,
        claims=claims,
        violations=check_assertions(split_sentences(text)),
    )


def verify_report(reports: Dict[str, GroundingReport]) -> Dict[str, Any]:
    """Aggregate verdict across sections. One failing section fails the report."""
    total = sum(len(r.claims) for r in reports.values())
    resolved = sum(r.resolved_count for r in reports.values())
    failed = [sid for sid, r in reports.items() if not r.passed]

    return {
        "passed": not failed,
        "status": PASS if not failed else FAIL,
        "failed_sections": failed,
        "numerals_total": total,
        "numerals_resolved": resolved,
        "coverage_pct": 100.0 if not total else round(resolved / total * 100, 1),
        "violation_count": sum(len(r.violations) for r in reports.values()),
        "sections": {sid: r.as_dict() for sid, r in reports.items()},
    }
