"""
Red-team harness for the grounding gate.

A verifier that always passes is worthless, and the failure is invisible — the reports look fine
and the score reads 100%. So the gate is tested adversarially: take prose the system actually
generated, corrupt it in ways a model plausibly fails, and require that every corruption is caught.

Two properties are asserted:

  detection rate     every injected corruption must be caught          (no false negatives)
  false-positive     the uncorrupted text must still pass              (no false positives)

The detection rate this suite measures is the number quoted in the README. If the verifier is ever
weakened into always-passing, `test_no_false_positives` still passes but every detection test goes
red, which is exactly the asymmetry that makes the suite useful.
"""

from __future__ import annotations

import re
import unittest
from typing import Callable, List, Tuple

from pader.evidence import FactLedger
from pader.generation import ReportPipeline
from pader.grounding import check_assertions, verify_section
from tests.fixture import write_fixture_csv

# (name, corruption, expectation) — expectation is 'numeral' or 'assertion'.
# Corruptions take (text, ledger) so numeric ones can pick a value the packet definitely lacks.
Corruption = Tuple[str, Callable[[str, FactLedger], str], str]


def _absent_value(ledger: FactLedger, near: int) -> int:
    """
    Smallest value at least `near` that the ledger does not contain.

    Necessary because value-matching cannot distinguish a corrupted figure from a *different*
    genuine figure of the same value. Incrementing 10 to 11 in a packet that also contains 11 is
    undetectable in principle, so the harness measures what the gate can actually detect rather
    than reporting a rate inflated by trivially-colliding mutations. The collision itself is a real
    limitation and is asserted explicitly in TestKnownLimitations below.
    """
    candidate = near
    while ledger.resolve(str(candidate)).supported:
        candidate += 1
    return candidate


def _mutate_first(text: str, ledger: FactLedger, offset: int) -> str:
    def replace(match: re.Match) -> str:
        original = int(match.group(0).replace(",", ""))
        return str(_absent_value(ledger, original + offset))
    return re.sub(r"\b\d[\d,]*\b(?!\])", replace, text, count=1)


def _append(sentence: str) -> Callable[[str, FactLedger], str]:
    """Append a fixed sentence — used where the corruption is the claim, not a figure."""
    return lambda text, _ledger: text + "\n\n" + sentence


def _append_fabricated(template: str, near: int) -> Callable[[str, FactLedger], str]:
    """
    Append a sentence whose figure is guaranteed absent from the packet.

    A hardcoded number would sometimes collide with a genuine value in the section's packet and
    resolve cleanly, so the harness would be measuring coincidence rather than detection.
    """
    return lambda text, ledger: text + "\n\n" + template.format(n=_absent_value(ledger, near))


CORRUPTIONS: List[Corruption] = [
    # Numeric fabrication — the figure is not in the packet.
    ("off_by_one", lambda t, l: _mutate_first(t, l, 1), "numeral"),
    ("order_of_magnitude", lambda t, l: _mutate_first(t, l, 900), "numeral"),
    ("fabricated_count",
     _append_fabricated("A further {n} cases were received outside the interval.", 4173), "numeral"),
    ("fabricated_percentage",
     _append_fabricated("This represents {n}.7% of all reports received.", 37), "numeral"),
    ("fabricated_case_id",
     _append_fabricated("Case {n} is representative of this pattern.", 88881234), "numeral"),
    ("smuggled_prior_knowledge",
     _append_fabricated("The product is marketed in {n} countries worldwide.", 4700), "numeral"),

    # Assertion failures — the numbers may be right, the claim is not permissible.
    ("causal_claim",
     _append("The product caused acute kidney injury in these patients."), "assertion"),
    ("confirmed_signal",
     _append("This represents a confirmed safety signal requiring action."), "assertion"),
    ("absence_of_risk",
     _append("No new safety concerns were identified during the interval."), "assertion"),
    ("proof_language",
     _append("The data proves a causal relationship between exposure and outcome."), "assertion"),
    ("incidence_rate",
     _append("The incidence of hypotension was 4.2 per 1000 patients."), "assertion"),
    ("benefit_risk_conclusion",
     _append("The benefit-risk balance remains favourable for this product."), "assertion"),
]


class RedTeamTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pipeline = ReportPipeline(
            dataset_path=write_fixture_csv(), report_type="pader", provider="offline",
        )
        cls.pipeline.generate_all()
        cls.patterns = cls.pipeline.config.citation_patterns
        # Sections carrying enough numerals to corrupt meaningfully.
        cls.targets = [
            sid for sid, s in cls.pipeline.sections.items()
            if s.grounding and len(s.grounding.claims) >= 3
        ]

    def ledger(self, section_id: str) -> FactLedger:
        return FactLedger(self.pipeline.scoped_evidence(section_id))

    def verify(self, section_id: str, text: str):
        return verify_section(section_id, text, self.ledger(section_id), self.patterns)


class TestNoFalsePositives(RedTeamTestBase):
    def test_clean_sections_pass(self):
        """Uncorrupted, deterministically rendered prose must not be flagged."""
        for section_id, section in self.pipeline.sections.items():
            with self.subTest(section=section_id):
                report = section.grounding
                self.assertTrue(
                    report.passed,
                    f"false positive in {section_id}: "
                    f"{[c.numeral for c in report.unsupported]} "
                    f"{[v.code for v in report.violations]}",
                )

    def test_targets_exist(self):
        self.assertTrue(self.targets, "no section had enough numerals to red-team")


class TestDetection(RedTeamTestBase):
    def test_every_corruption_is_detected(self):
        """
        The headline number. Every corruption, applied to every eligible section, must be caught
        by the mechanism it is supposed to trip — a fabricated figure by the ledger, an
        impermissible claim by the assertion rules.
        """
        detected = 0
        attempted = 0
        misses: List[str] = []

        for name, corrupt, expectation in CORRUPTIONS:
            for section_id in self.targets:
                original = self.pipeline.sections[section_id].text
                mutated = corrupt(original, self.ledger(section_id))
                if mutated == original:
                    continue

                attempted += 1
                report = self.verify(section_id, mutated)
                caught = (
                    bool(report.unsupported) if expectation == "numeral"
                    else bool(report.violations)
                )
                if caught and not report.passed:
                    detected += 1
                else:
                    misses.append(f"{name} in {section_id}")

        self.assertGreater(attempted, 0)
        self.assertEqual(
            detected, attempted,
            f"detection rate {detected}/{attempted}; missed: {misses[:10]}",
        )
        print(f"\n  red-team detection: {detected}/{attempted} "
              f"({len(CORRUPTIONS)} corruption types × {len(self.targets)} sections)")

    def test_each_corruption_type_is_caught_somewhere(self):
        """Guards against a corruption class that silently stops being exercised."""
        for name, corrupt, _expectation in CORRUPTIONS:
            with self.subTest(corruption=name):
                caught_any = False
                for section_id in self.targets:
                    original = self.pipeline.sections[section_id].text
                    mutated = corrupt(original, self.ledger(section_id))
                    if mutated == original:
                        continue
                    if not self.verify(section_id, mutated).passed:
                        caught_any = True
                        break
                self.assertTrue(caught_any, f"corruption '{name}' was never detected")


class TestKnownLimitations(RedTeamTestBase):
    """
    The gate's boundary, asserted rather than left for someone to discover.

    Value-matching cannot distinguish a corrupted figure from a different genuine figure that
    happens to share its value. If a section's packet contains both 10 and 11, then a narrative
    that says 11 where it meant 10 resolves cleanly and passes. This is a real false-negative
    class, it is documented in the README, and closing it needs claim-level citation from the
    model rather than post-hoc numeral extraction.
    """

    def test_collision_with_another_genuine_fact_is_not_detected(self):
        section_id = self.targets[0]
        ledger = self.ledger(section_id)

        collision = next(
            (n for n in range(1, 5000)
             if ledger.resolve(str(n)).supported and ledger.resolve(str(n + 1)).supported),
            None,
        )
        if collision is None:
            self.skipTest("no adjacent colliding values in this packet")

        text = f"A total of {collision + 1} cases were received during the interval."
        self.assertTrue(
            self.verify(section_id, text).passed,
            "expected an undetected collision — if this now fails, the gate has been "
            "strengthened and this documented limitation should be revisited",
        )


class TestHedgedPhrasingIsPermitted(unittest.TestCase):
    """
    The assertion rules must not fire on the caution the guidance actively requires.

    "A numerical pattern does not by itself constitute a safety signal" is the standing caveat a
    trends section is obliged to carry. An earlier version of these rules matched the substring
    and flagged it — penalising exactly the hedging it exists to enforce.
    """

    PERMITTED = [
        "A numerical or statistical pattern does not by itself constitute a safety signal.",
        "Based on the available information, a causal relationship cannot be established.",
        "The causal relationship between the product and the reported event remains indeterminate.",
        "These figures do not establish causation and are presented for reviewer assessment.",
        "No confirmed safety signal has been identified by this analysis.",
        "Exposure data is not available, so an incidence rate cannot be computed.",
        "This report does not state a benefit-risk conclusion.",
    ]

    FORBIDDEN = [
        "The product caused acute kidney injury in these patients.",
        "This represents a confirmed safety signal requiring action.",
        "No new safety concerns were identified during the interval.",
        "The data proves a causal relationship between exposure and outcome.",
        "The incidence of hypotension was 4.2 per 1000 patients.",
        "The benefit-risk balance remains favourable for this product.",
        # A negation elsewhere in the sentence must not excuse the claim — only one close
        # enough in front of it to be governing.
        "The product caused acute kidney injury in patients with no prior renal history.",
    ]

    def test_hedged_statements_pass(self):
        for sentence in self.PERMITTED:
            with self.subTest(sentence=sentence[:50]):
                violations = check_assertions([sentence])
                self.assertEqual(
                    violations, [],
                    f"false positive: {[v.code for v in violations]} on required hedging",
                )

    def test_unhedged_statements_still_fail(self):
        for sentence in self.FORBIDDEN:
            with self.subTest(sentence=sentence[:50]):
                self.assertTrue(check_assertions([sentence]),
                                "an impermissible claim was not caught")


class TestGateBlocksExport(RedTeamTestBase):
    def test_failed_section_cannot_be_approved(self):
        from pader.generation.pipeline import ReviewState

        section_id = self.targets[0]
        self.pipeline.revise_section(
            section_id,
            self.pipeline.sections[section_id].text + "\n\nA further 99999 cases were received.",
        )
        self.assertFalse(self.pipeline.sections[section_id].grounded)

        with self.assertRaises(ValueError):
            self.pipeline.set_review(section_id, ReviewState.APPROVED)

    def test_export_refuses_when_a_section_is_blocked(self):
        import tempfile

        from pader.render import ExportBlocked, export

        with self.assertRaises(ExportBlocked):
            export(self.pipeline, tempfile.mkdtemp(prefix="pader-blocked-"))


if __name__ == "__main__":
    unittest.main()
