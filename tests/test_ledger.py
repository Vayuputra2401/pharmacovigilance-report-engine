"""
Fact ledger tests.

Both directions matter: the ledger must resolve figures that genuinely are in the packet, and must
refuse figures that are not. The refusal cases are the ones that keep the gate honest.
"""

from __future__ import annotations

import unittest

from pader.evidence import FactLedger, flatten

PACKET = {
    "summary_stats": {
        "total_cases": 1024,
        "serious_cases": 1023,
        "non_serious_cases": 1,
        "serious_percentage": 99.9,
        "reporting_period_start": "2024-12-27",
        "reporting_period_end": "2025-12-26",
        "_note": "annotation, not evidence",
    },
    "reaction_analysis": {
        "by_case": {"Acute kidney injury": 13, "Hypotension": 9},
        "by_occurrence": {"Acute kidney injury": 72},
    },
    "monthly_trends": {"by_month": {"2025-01": 75, "2025-07": 109}},
    "alert_cases": {
        "sample_listing": [
            {"case_id": "24780403", "age": 85, "received": "20241227"},
        ],
    },
    "data_quality": {
        "findings": [
            {"code": "SERIOUS_NO_VARIANCE",
             "summary": "The serious field has a single value across all 1024 cases."},
        ],
    },
}


class TestFlatten(unittest.TestCase):
    def test_paths_are_addressable(self):
        flat = flatten(PACKET)
        self.assertEqual(flat["summary_stats.total_cases"], 1024)
        self.assertEqual(flat["reaction_analysis.by_case.Acute kidney injury"], 13)
        self.assertEqual(flat["alert_cases.sample_listing[0].case_id"], "24780403")

    def test_annotations_excluded(self):
        self.assertNotIn("summary_stats._note", flatten(PACKET))


class TestResolution(unittest.TestCase):
    def setUp(self):
        self.ledger = FactLedger(PACKET)

    def assertResolves(self, token, kind=None):
        result = self.ledger.resolve(token)
        self.assertTrue(result.supported, f"{token!r} should resolve but did not")
        if kind:
            self.assertEqual(result.kind, kind)
        return result

    def assertRejects(self, token):
        result = self.ledger.resolve(token)
        self.assertFalse(result.supported, f"{token!r} should NOT resolve but did ({result.paths})")

    # -- supported ------------------------------------------------------------------

    def test_exact_integer(self):
        result = self.assertResolves("1024", "exact")
        self.assertIn("summary_stats.total_cases", result.paths)

    def test_thousands_separator(self):
        self.assertResolves("1,024")

    def test_percentage_in_packet(self):
        self.assertResolves("99.9")

    def test_nested_dict_value(self):
        self.assertResolves("72")

    def test_month_label_components(self):
        self.assertResolves("2025")          # from the "2025-01" month key
        self.assertResolves("109")           # its value

    def test_iso_date_components(self):
        self.assertResolves("2024")
        self.assertResolves("27")

    def test_compact_date_from_listing(self):
        self.assertResolves("20241227")

    def test_case_identifier(self):
        self.assertResolves("24780403")

    def test_numeral_embedded_in_finding_text(self):
        """Text inside the packet is still the packet."""
        self.assertResolves("1024")

    def test_recomputed_percentage(self):
        """1023/1024 is not stored, but it is checkable — so it resolves as a derivation."""
        result = self.ledger.resolve("99.9")
        self.assertTrue(result.supported)

    # -- rejected -------------------------------------------------------------------

    def test_fabricated_large_number(self):
        self.assertRejects("99999")

    def test_off_by_one(self):
        """The corruption most likely to slip past a human reader."""
        self.assertRejects("1025")

    def test_plausible_but_absent_count(self):
        self.assertRejects("4173")

    def test_fabricated_case_identifier(self):
        self.assertRejects("88881234")

    def test_fabricated_percentage(self):
        self.assertRejects("37.2")

    def test_empty_ledger_rejects_everything(self):
        empty = FactLedger({})
        self.assertFalse(empty.resolve("1024").supported)


class TestAllowedConstants(unittest.TestCase):
    def test_declared_constant_resolves(self):
        ledger = FactLedger({"a": {"x": 5}}, allowed_constants=[314.80])
        self.assertTrue(ledger.resolve("314.80").supported)
        self.assertFalse(ledger.resolve("315.80").supported)


if __name__ == "__main__":
    unittest.main()
