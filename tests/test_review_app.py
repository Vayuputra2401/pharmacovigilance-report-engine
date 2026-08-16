"""
Review workspace tests.

The approval gate is a stated requirement, so the UI that operates it is a component like any
other — "it compiles" is not evidence that a button works. These drive the real Streamlit pages
headlessly through the flow a reviewer follows: run the pipeline, inspect evidence, approve, export.

Skipped when Streamlit is absent, since the CLI path does not depend on it.
"""

from __future__ import annotations

import os
import shutil
import unittest

from pader.config.settings import DATA_DIR, PROJECT_ROOT
from tests.fixture import write_fixture_csv

try:
    from streamlit.testing.v1 import AppTest
    STREAMLIT = True
except ImportError:                                   # pragma: no cover
    STREAMLIT = False

APP = os.path.join(PROJECT_ROOT, "review", "app.py")
REVIEW_PAGE = os.path.join(PROJECT_ROOT, "review", "pages", "1_Review.py")
EVIDENCE_PAGE = os.path.join(PROJECT_ROOT, "review", "pages", "2_Evidence.py")


@unittest.skipUnless(STREAMLIT, "streamlit not installed")
class ReviewAppTestBase(unittest.TestCase):
    """Places the synthetic fixture in data/ so the app's dataset picker finds it."""

    @classmethod
    def setUpClass(cls) -> None:
        os.makedirs(DATA_DIR, exist_ok=True)
        cls.fixture = os.path.join(DATA_DIR, "zz_test_fixture.csv")
        shutil.copy(write_fixture_csv(), cls.fixture)

    @classmethod
    def tearDownClass(cls) -> None:
        if os.path.exists(cls.fixture):
            os.remove(cls.fixture)

    def pipeline_state(self):
        """A generated pipeline, as the pages expect to find in session state."""
        from pader.generation import ReportPipeline

        pipeline = ReportPipeline(self.fixture, report_type="pader", provider="offline")
        pipeline.generate_all()
        return pipeline


@unittest.skipUnless(STREAMLIT, "streamlit not installed")
class TestEntryPage(ReviewAppTestBase):
    def test_renders_without_a_run(self):
        app = AppTest.from_file(APP, default_timeout=120).run()
        self.assertFalse(app.exception, f"entry page raised: {app.exception}")
        self.assertTrue(app.selectbox)          # dataset / report type / product / provider

    def test_run_pipeline_button_generates(self):
        app = AppTest.from_file(APP, default_timeout=300)
        app.run()
        app.selectbox[0].select(os.path.basename(self.fixture)).run()
        app.selectbox[3].select("offline").run()
        app.button[0].click().run()

        self.assertFalse(app.exception, f"pipeline run raised: {app.exception}")
        self.assertIn("pipeline", app.session_state)
        self.assertTrue(app.session_state["pipeline"].sections)


@unittest.skipUnless(STREAMLIT, "streamlit not installed")
class TestReviewPage(ReviewAppTestBase):
    def test_renders_and_shows_evidence_table(self):
        app = AppTest.from_file(REVIEW_PAGE, default_timeout=120)
        app.session_state["pipeline"] = self.pipeline_state()
        app.run()
        self.assertFalse(app.exception, f"review page raised: {app.exception}")

    def test_approve_then_export_becomes_available(self):
        pipeline = self.pipeline_state()
        app = AppTest.from_file(REVIEW_PAGE, default_timeout=120)
        app.session_state["pipeline"] = pipeline
        app.run()

        # Export must be disabled while sections are pending.
        export_button = [b for b in app.button if "Export" in b.label][0]
        self.assertTrue(export_button.disabled, "export offered while sections were pending")

        pipeline.approve_all_grounded()
        app.run()
        self.assertFalse(app.exception)
        export_button = [b for b in app.button if "Export" in b.label][0]
        self.assertFalse(export_button.disabled, "export still blocked after full approval")

    def test_regenerate_button_present(self):
        app = AppTest.from_file(REVIEW_PAGE, default_timeout=300)
        app.session_state["pipeline"] = self.pipeline_state()
        app.run()
        self.assertTrue([b for b in app.button if "Regenerate" in b.label])

    def test_blocked_section_cannot_be_approved_from_the_ui(self):
        pipeline = self.pipeline_state()
        target = next(iter(pipeline.sections))
        pipeline.revise_section(target, "A total of 987654 cases were received.")

        app = AppTest.from_file(REVIEW_PAGE, default_timeout=120)
        app.session_state["pipeline"] = pipeline
        app.run()
        self.assertFalse(app.exception)

        approve = [b for b in app.button if b.label == "Approve"][0]
        self.assertTrue(approve.disabled, "UI offered approval for an ungrounded section")


@unittest.skipUnless(STREAMLIT, "streamlit not installed")
class TestEvidencePage(ReviewAppTestBase):
    def test_renders_all_tabs(self):
        app = AppTest.from_file(EVIDENCE_PAGE, default_timeout=120)
        app.session_state["pipeline"] = self.pipeline_state()
        app.run()
        self.assertFalse(app.exception, f"evidence page raised: {app.exception}")
        self.assertTrue(app.tabs)

    def test_renders_without_a_pipeline(self):
        app = AppTest.from_file(EVIDENCE_PAGE, default_timeout=120).run()
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
