"""Grounding verification — the gate that blocks unsupported prose from being exported."""

from pader.grounding.rules import FORBIDDEN_ASSERTIONS, RuleViolation, check_assertions
from pader.grounding.verifier import (
    FAIL,
    PASS,
    GroundingReport,
    NumeralClaim,
    redact,
    split_sentences,
    verify_report,
    verify_section,
)

__all__ = [
    "FORBIDDEN_ASSERTIONS", "RuleViolation", "check_assertions",
    "FAIL", "PASS", "GroundingReport", "NumeralClaim",
    "redact", "split_sentences", "verify_report", "verify_section",
]
