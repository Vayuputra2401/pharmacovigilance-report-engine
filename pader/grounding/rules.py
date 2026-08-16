"""
Assertion rules.

Grounding catches numbers that aren't in the data. These rules catch the other failure mode: a
sentence whose *numbers* are all correct but whose claim is not something a periodic report may
make from spontaneous data.

The starter guide is explicit — "a statistical or numerical pattern is not automatically a safety
signal", and the challenge brief calls out "no safety concerns were identified" as a sentence the
system must not produce unless something actually establishes it. Spontaneous ICSR data has no
denominator, so it cannot establish causation, incidence or absence of risk.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional, Pattern, Tuple


@dataclass(frozen=True)
class AssertionRule:
    code: str
    pattern: Pattern
    reason: str
    unless: Optional[Pattern] = None      # sentence-level exemption

    def violated_by(self, sentence: str) -> Optional[re.Match]:
        """
        Match, unless a negation appears close enough in front of it to be governing.

        Proximity rather than sentence-wide: "no confirmed safety signal was identified" is hedged,
        but "the product caused injury in patients with no prior history" is not — a sentence-wide
        exemption would excuse the second because the word "no" appears somewhere in it.
        """
        match = self.pattern.search(sentence)
        if match and self.unless:
            window = sentence[max(0, match.start() - NEGATION_WINDOW):match.start()]
            if self.unless.search(window):
                return None
        return match


def _rule(code: str, pattern: str, reason: str, unless: Optional[str] = None) -> AssertionRule:
    return AssertionRule(
        code,
        re.compile(pattern, re.IGNORECASE),
        reason,
        re.compile(unless, re.IGNORECASE) if unless else None,
    )


# Standard hedged and negated formulations. These are the phrasings the reporting guidance
# actively requires — "a numerical pattern does not by itself constitute a safety signal",
# "a causal relationship cannot be established" — so a rule that fires on them would penalise
# exactly the caution it exists to enforce.
# How far in front of a match a negation still counts as governing it.
NEGATION_WINDOW = 70

# Kept narrow on purpose. Broad exemptions ("pending", "for reviewer assessment") would excuse a
# genuinely impermissible sentence that merely mentioned review somewhere, so only explicit
# negation and the standard indeterminacy formulations qualify.
_HEDGED = (
    r"\b(?:no|not|never|cannot|neither|nor)\b"
    r"|\b(?:does|do|did|is|are|was|were|has|have|had|can|could|would)\s+not\b"
    r"|\bn't\b"
    r"|\bremains?\s+(?:indeterminate|unestablished|unconfirmed|to be (?:determined|assessed))\b"
)


FORBIDDEN_ASSERTIONS: Tuple[AssertionRule, ...] = (
    _rule(
        "CAUSAL_CLAIM",
        r"\b(?:caus(?:e|es|ed|ing)|attributable to|resulted from|due to the (?:product|drug))\b",
        "Asserts causation. Spontaneous reports establish temporal association at most; "
        "causality requires assessment against the label and comparative data.",
        unless=_HEDGED,
    ),
    _rule(
        "CONFIRMED_SIGNAL",
        r"\bconfirmed\s+(emerging\s+)?(safety\s+)?signal\b|\bconstitutes?\s+a\s+safety\s+signal\b"
        r"|\b(?:validated|established)\s+safety\s+signal\b",
        "Declares a validated safety signal. Signal validation is a reviewer determination, not "
        "an output of frequency counting.",
        unless=_HEDGED,
    ),
    _rule(
        "ABSENCE_OF_RISK",
        r"\bno\s+(new\s+)?safety\s+(concerns?|signals?|issues?|risks?)\s+(were\s+|was\s+)?"
        r"(identified|detected|found|observed|raised)\b",
        "Asserts absence of risk. Nothing in a case-count analysis establishes that no concern "
        "exists; absence of evidence is not evidence of absence.",
    ),
    _rule(
        "PROOF_LANGUAGE",
        r"\b(proves?|proven|demonstrates? that .{0,30}\bcaus|establishes? a causal)\b",
        "Claims proof of a relationship the data cannot support.",
        unless=_HEDGED,
    ),
    _rule(
        # Any incidence/prevalence wording in a sentence that also carries a figure, plus the
        # explicit "N per 1000 patients" and "rate of N" constructions.
        "INCIDENCE_CLAIM",
        r"\b(?:incidence|prevalence)\b(?=[^.!?]{0,120}\d)"
        r"|\bper\s+\d[\d,]*\s*(?:patients?|persons?|patient[-\s]years?|exposed)\b"
        r"|\b(?:reporting|event|occurrence)\s+rate\s+of\s+\d"
        r"|\brisk\s+of\s+\d",
        "States an incidence, prevalence or reporting rate. Spontaneous reporting has no exposure "
        "denominator, so rates of this kind are not computable from this dataset.",
    ),
    _rule(
        "FAVOURABLE_BENEFIT_RISK",
        r"\bbenefit[-\s]risk\s+(balance\s+|profile\s+)?(remains?\s+|is\s+)(favou?rable|positive|unchanged)\b",
        "Concludes a benefit-risk position. This requires efficacy and exposure data that are "
        "not part of this dataset.",
    ),
)


@dataclass
class RuleViolation:
    code: str
    reason: str
    sentence: str
    matched_text: str


def check_assertions(sentences: List[str]) -> List[RuleViolation]:
    """Return every forbidden assertion found across the given sentences."""
    violations: List[RuleViolation] = []
    for sentence in sentences:
        for rule in FORBIDDEN_ASSERTIONS:
            match = rule.violated_by(sentence)
            if match:
                violations.append(
                    RuleViolation(rule.code, rule.reason, sentence.strip(), match.group(0))
                )
    return violations
