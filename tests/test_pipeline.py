"""
Pipeline, scoping, provenance and rendering tests.
"""

from __future__ import annotations

import os
import tempfile
import unittest

from pader.evidence import analysis_fingerprint
from pader.generation import ReportPipeline, ReviewState
from pader.generation.builder import build_system_instruction
from pader.render import ExportBlocked, assemble, export
from pader.render.html import markdown_to_html
from tests.fixture import write_fixture_csv


class PipelineTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dataset = write_fixture_csv()
        cls.pipeline = ReportPipeline(cls.dataset, report_type="pader", provider="offline")
        cls.pipeline.generate_all()


class TestEvidenceScoping(PipelineTestBase):
    def test_section_sees_only_what_it_declared(self):
        section = self.pipeline.config.section("history_actions")
        evidence = self.pipeline.scoped_evidence("history_actions")
        self.assertEqual(set(evidence), set(section.requires_analysis))
        # The section that reports "no actions" must not be handed case counts it could misuse.
        self.assertNotIn("summary_stats", evidence)
        self.assertNotIn("reaction_analysis", evidence)

    def test_scoping_rejects_uncomputed_analysis(self):
        with self.assertRaises(KeyError):
            self.pipeline.packet.scope(["not_an_analysis"])

    def test_prompt_carries_no_raw_data(self):
        instruction = build_system_instruction(
            self.pipeline.config, self.pipeline.config.section("narrative_summary")
        )
        self.assertNotIn("safetyreportid", instruction)
        self.assertNotIn("90000001", instruction)


class TestProvenance(PipelineTestBase):
    def test_fingerprints_recorded(self):
        provenance = self.pipeline.packet.provenance
        self.assertEqual(len(provenance.dataset_sha256), 64)
        self.assertEqual(len(provenance.analysis_sha256), 64)
        self.assertEqual(provenance.report_type, "PADER")

    def test_analysis_is_reproducible(self):
        """Same dataset and config must produce an identical analysis fingerprint."""
        again = ReportPipeline(self.dataset, report_type="pader", provider="offline")
        self.assertEqual(
            analysis_fingerprint(self.pipeline.packet.results),
            analysis_fingerprint(again.packet.results),
        )

    def test_offline_sections_attributed_to_the_renderer(self):
        for section in self.pipeline.sections.values():
            self.assertEqual(section.provider, "offline")
            self.assertEqual(section.model, "deterministic-renderer")


class TestReviewGate(PipelineTestBase):
    def setUp(self):
        self.pipeline = ReportPipeline(self.dataset, report_type="pader", provider="offline")
        self.pipeline.generate_all()

    def test_generation_leaves_everything_pending(self):
        self.assertEqual(len(self.pipeline.pending_sections()), len(self.pipeline.sections))
        self.assertFalse(self.pipeline.ready_to_export())

    def test_export_refuses_while_pending(self):
        with self.assertRaises(ExportBlocked):
            export(self.pipeline, tempfile.mkdtemp(prefix="pader-pending-"))

    def test_export_succeeds_once_approved(self):
        self.pipeline.approve_all_grounded()
        self.assertTrue(self.pipeline.ready_to_export())
        written = export(self.pipeline, tempfile.mkdtemp(prefix="pader-ok-"), formats=["md"])
        self.assertTrue(os.path.exists(written["md"]))

    def test_forced_export_is_marked_as_draft(self):
        directory = tempfile.mkdtemp(prefix="pader-forced-")
        written = export(self.pipeline, directory, formats=["md"], force=True)
        self.assertIn("DRAFT-NOT-FOR-SUBMISSION", written["md"])
        with open(written["md"], encoding="utf-8") as handle:
            self.assertIn("NOT FOR SUBMISSION", handle.read())

    def test_reviewer_edits_are_re_verified(self):
        self.pipeline.revise_section("history_actions", "A total of 7777 actions were taken.")
        self.assertFalse(self.pipeline.sections["history_actions"].grounded)


class TestAssembledDocument(PipelineTestBase):
    def setUp(self):
        self.pipeline.approve_all_grounded()
        self.document = assemble(self.pipeline, trace=True)

    def test_absent_metadata_shown_as_not_supplied(self):
        self.assertIn("Not supplied", self.document)

    def test_provenance_block_present(self):
        self.assertIn("Report Provenance and Verification", self.document)
        self.assertIn("sha256:", self.document)

    def test_evidence_trace_appendix_present(self):
        self.assertIn("Appendix A — Evidence Trace", self.document)
        self.assertIn("[^F001]", self.document)

    def test_every_configured_section_rendered(self):
        for section in self.pipeline.config.sections:
            self.assertIn(section.title, self.document)


class TestHtmlRendering(unittest.TestCase):
    def test_pipe_tables_become_html_tables(self):
        """The previous exporter wrapped tables in <p>, destroying every one of them."""
        html = markdown_to_html("| A | B |\n| --- | --- |\n| 1 | 2 |\n")
        self.assertIn("<table>", html)
        self.assertIn("<th>A</th>", html)
        self.assertIn("<td>1</td>", html)

    def test_footnote_markers_become_links(self):
        self.assertIn('href="#F001"', markdown_to_html("A total of 1,024 cases[^F001] were seen."))

    def test_headings_and_rules(self):
        html = markdown_to_html("## Heading\n\n---\n")
        self.assertIn("<h2>Heading</h2>", html)
        self.assertIn("<hr>", html)


class TestSecondReportType(unittest.TestCase):
    def test_psur_runs_on_the_same_code(self):
        """
        The Real Test: a second report type, added as configuration only.

        If this passes while `git log` shows no Python change alongside psur.yaml, the
        generalisation claim is demonstrated rather than asserted.
        """
        pipeline = ReportPipeline(write_fixture_csv(), report_type="psur", provider="offline")
        pipeline.generate_all()
        self.assertEqual(len(pipeline.sections), len(pipeline.config.sections))
        self.assertTrue(pipeline.grounding_summary()["passed"])

    def test_scope_exclusions_reach_the_prompt(self):
        pipeline = ReportPipeline(write_fixture_csv(), report_type="psur", provider="offline")
        instruction = build_system_instruction(
            pipeline.config, pipeline.config.section("introduction")
        )
        self.assertIn("exposure", instruction.lower())


if __name__ == "__main__":
    unittest.main()
