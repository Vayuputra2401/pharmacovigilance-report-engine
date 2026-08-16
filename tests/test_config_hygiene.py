"""
Configuration and prompt hygiene.

The single most damaging defect in the previous version of this system was numeric literals in the
prompt files — figures transcribed from a sample document that the model then dutifully repeated,
overriding the evidence packet. `test_no_numeric_literals_in_prompts` exists so that cannot recur
silently.
"""

from __future__ import annotations

import re
import unittest

from pader.analysis import available
from pader.config.settings import (
    ConfigError,
    available_report_types,
    load_product_config,
    load_report_config,
)

# Two or more consecutive digits in an instruction is almost always a transcribed figure.
# Regulatory citations are matched first and excused by name.
_LITERAL = re.compile(r"\b\d[\d,]*(?:\.\d+)?\b")
_CITATION = re.compile(
    r"21\s*CFR\s*(?:§\s*)?314\.\d+(?:\s*\([a-z0-9]+\))*"
    r"|ICH\s*E2[A-F](?:\s*\(R\d\))?"
    r"|GVP\s*Module\s*[IVX]+"
    r"|\b15[-\s]?day\b",
    re.IGNORECASE,
)


class TestPromptHygiene(unittest.TestCase):
    def test_no_numeric_literals_in_prompts(self):
        """
        No instruction may contain a figure about the data.

        A prompt that says "state that there were 1,024 cases" is not grounded generation — it is
        dictation, and it survives even when the dataset changes underneath it.
        """
        offenders = []

        for report_type in available_report_types():
            config = load_report_config(report_type)
            blocks = [("system_preamble", config.system_preamble)]
            blocks += [(f"section:{s.id}", s.instruction) for s in config.sections]
            blocks += [(f"title:{s.id}", "") for s in config.sections]  # titles checked separately

            for label, text in blocks:
                scrubbed = _CITATION.sub(" ", text)
                for match in _LITERAL.finditer(scrubbed):
                    token = match.group(0)
                    if len(token.replace(",", "").replace(".", "")) >= 2:
                        offenders.append(f"{report_type}/{label}: {token!r}")

        self.assertEqual(
            offenders, [],
            "numeric literals found in prompt text — figures must reach the model through the "
            f"evidence packet only: {offenders}",
        )

    def test_preamble_forbids_the_claims_the_rules_catch(self):
        for report_type in available_report_types():
            preamble = load_report_config(report_type).system_preamble.lower()
            with self.subTest(report=report_type):
                self.assertIn("causation", preamble)
                self.assertIn("packet", preamble)


class TestReportConfigs(unittest.TestCase):
    def test_at_least_two_report_types_exist(self):
        """A single report type proves nothing about generalisation."""
        self.assertGreaterEqual(len(available_report_types()), 2)

    def test_every_section_declares_resolvable_analyses(self):
        registered = set(available())
        for report_type in available_report_types():
            config = load_report_config(report_type)
            for section in config.sections:
                with self.subTest(report=report_type, section=section.id):
                    self.assertTrue(section.requires_analysis)
                    unknown = set(section.requires_analysis) - registered
                    self.assertEqual(unknown, set(), f"unregistered analyses: {unknown}")

    def test_every_section_has_an_instruction(self):
        for report_type in available_report_types():
            for section in load_report_config(report_type).sections:
                with self.subTest(report=report_type, section=section.id):
                    self.assertTrue(section.instruction.strip())

    def test_report_types_share_analyses(self):
        """The reuse claim, asserted rather than described."""
        configs = [load_report_config(name) for name in available_report_types()]
        shared = set(configs[0].required_analyses)
        for config in configs[1:]:
            shared &= set(config.required_analyses)
        self.assertGreaterEqual(len(shared), 5, f"only {shared} shared across report types")

    def test_section_with_no_evidence_is_rejected(self):
        from pader.config.settings import SectionConfig
        with self.assertRaises(ConfigError):
            SectionConfig(id="x", title="X", requires_analysis=[], instruction="write something")


class TestProductConfig(unittest.TestCase):
    def test_unknown_metadata_is_not_fabricated(self):
        """
        Absent identifiers must surface as 'Not supplied'.

        The previous version hardcoded an invented NDA number and marketing authorisation holder.
        A report asserting the wrong application number is worse than one asserting none.
        """
        product = load_product_config("bisoprolol")
        self.assertEqual(product["application_number"], "Not supplied")
        self.assertEqual(product["marketing_authorisation_holder"], "Not supplied")
        self.assertEqual(product["product_name"], "Bisoprolol")


if __name__ == "__main__":
    unittest.main()
