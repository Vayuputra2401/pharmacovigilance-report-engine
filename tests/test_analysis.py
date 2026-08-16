"""
Deterministic analysis tests.

These pin the numbers the whole report rests on. Every expected value is derived by hand from
`tests/fixture.py`, not copied from a previous run — a test that asserts whatever the code
currently returns proves nothing.
"""

from __future__ import annotations

import unittest

from pader.analysis import registry
from pader.analysis.registry import CircularDependencyError, UnknownAnalysisError
from pader.data_layer import load_icsr_dataset, split_frames
from tests.fixture import EXPECTED, write_fixture_csv


class AnalysisTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.path = write_fixture_csv()
        frame = load_icsr_dataset(cls.path)
        cls.raw_df, cls.case_df = split_frames(frame)

    def resolve(self, *names):
        return registry.resolve(names, self.raw_df, self.case_df, {"product_name": "Fixture"})


class TestSummaryStats(AnalysisTestBase):
    def test_case_deduplication(self):
        stats = self.resolve("summary_stats")["summary_stats"]
        self.assertEqual(stats["total_rows"], EXPECTED["total_rows"])
        self.assertEqual(stats["total_cases"], EXPECTED["total_cases"])

    def test_seriousness_and_expedited_are_counted_separately(self):
        stats = self.resolve("summary_stats")["summary_stats"]
        self.assertEqual(stats["serious_cases"], EXPECTED["serious_cases"])
        self.assertEqual(stats["non_serious_cases"], EXPECTED["non_serious_cases"])
        self.assertEqual(stats["expedited_15day_alert_cases"], EXPECTED["expedited_cases"])
        # The two populations are close but not identical; conflating them is the bug this guards.
        self.assertNotEqual(stats["serious_cases"], stats["expedited_15day_alert_cases"])

    def test_period_derived_from_data(self):
        stats = self.resolve("summary_stats")["summary_stats"]
        self.assertEqual(stats["reporting_period_start"], EXPECTED["period_start"])
        self.assertEqual(stats["reporting_period_end"], EXPECTED["period_end"])


class TestReactionAnalysis(AnalysisTestBase):
    def setUp(self):
        self.rx = self.resolve("reaction_analysis")["reaction_analysis"]

    def test_sentinel_terms_excluded(self):
        """'Unknown' is not a Preferred Term and must not appear in any ranking."""
        self.assertNotIn("Unknown", self.rx["by_occurrence"])
        self.assertNotIn("Unknown", self.rx["by_case"])
        self.assertEqual(self.rx["rows_without_codeable_pt"], EXPECTED["rows_without_codeable_pt"])

    def test_both_counting_units_published(self):
        self.assertEqual(self.rx["by_case"]["Acute kidney injury"],
                         EXPECTED["acute_kidney_injury_by_case"])
        self.assertEqual(self.rx["by_occurrence"]["Hypotension"],
                         EXPECTED["hypotension_by_occurrence"])

    def test_comma_joined_terms_are_split(self):
        self.assertIn("Bradycardia", self.rx["by_occurrence"])
        self.assertIn("Dizziness", self.rx["by_occurrence"])

    def test_soc_marked_unavailable(self):
        self.assertFalse(self.rx["_soc_available"])


class TestDemographicsAndQuality(AnalysisTestBase):
    def test_missing_age_not_imputed(self):
        demo = self.resolve("demographics")["demographics"]
        self.assertEqual(demo["age_groups"]["Not reported"], 2)
        self.assertEqual(sum(demo["age_groups"].values()), EXPECTED["total_cases"])

    def test_sex_buckets_total_to_cases(self):
        demo = self.resolve("demographics")["demographics"]
        self.assertEqual(sum(demo["sex"].values()), EXPECTED["total_cases"])

    def test_quality_flags_serious_field_with_no_variance(self):
        findings = self.resolve("data_quality")["data_quality"]["findings"]
        codes = {f["code"] for f in findings}
        self.assertIn("SERIOUS_NO_VARIANCE", codes)
        self.assertIn("UNCODEABLE_REACTION_TERMS", codes)
        self.assertIn("SERIOUS_EXPEDITE_DIVERGENCE", codes)

    def test_no_actions_are_invented(self):
        actions = self.resolve("safety_actions")["safety_actions"]
        self.assertFalse(actions["actions_supplied"])
        self.assertEqual(actions["actions"], [])


class TestRegistry(AnalysisTestBase):
    def test_only_requested_analyses_are_computed(self):
        results = self.resolve("demographics")
        self.assertEqual(set(results), {"demographics"})

    def test_dependencies_resolved_transitively(self):
        results = self.resolve("alert_cases")
        self.assertIn("summary_stats", results)      # declared dependency, pulled in automatically

    def test_unknown_analysis_is_rejected(self):
        with self.assertRaises(UnknownAnalysisError):
            self.resolve("no_such_analysis")

    def test_registry_is_populated(self):
        self.assertIn("summary_stats", registry.available())
        self.assertIn("data_quality", registry.available())


if __name__ == "__main__":
    unittest.main()
