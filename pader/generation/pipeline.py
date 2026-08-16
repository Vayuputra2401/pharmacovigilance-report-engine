"""
Report pipeline.

    dataset -> validate -> resolve analyses -> evidence packet
            -> per section: scope -> assemble prompt -> generate -> verify
            -> human review -> assemble -> export

The pipeline is report-type agnostic. It reads a `ReportConfig`, asks the registry for whatever
analyses that config names, and drives sections in the order the config declares them. Supporting a
new report type means adding a YAML file.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

from pader.analysis import registry
from pader.config.settings import ReportConfig, SectionConfig, load_product_config, load_report_config
from pader.data_layer import load_icsr_dataset, split_frames, validate_icsr_dataset
from pader.evidence import (
    EvidencePacket,
    FactLedger,
    Provenance,
    analysis_fingerprint,
    dataset_fingerprint,
)
from pader.generation.builder import build_system_instruction, build_task, preview
from pader.grounding import GroundingReport, verify_report, verify_section
from pader.llm import LLMRouter

log = logging.getLogger(__name__)


class ReviewState(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    FLAGGED = "flagged"


@dataclass
class Section:
    """One generated section: its prose, how it was produced, and whether it is fit to export."""
    config: SectionConfig
    text: str = ""
    provider: str = ""
    model: str = ""
    fell_back: bool = False
    error: Optional[str] = None
    grounding: Optional[GroundingReport] = None
    review: ReviewState = ReviewState.PENDING
    reviewer_note: str = ""

    @property
    def id(self) -> str:
        return self.config.id

    @property
    def title(self) -> str:
        return self.config.title

    @property
    def grounded(self) -> bool:
        return bool(self.grounding and self.grounding.passed)

    @property
    def exportable(self) -> bool:
        """
        Both gates must clear: the machine check and the human one.

        Grounding failure cannot be overridden by approval — a reviewer may reject prose the
        verifier accepted, but may not approve prose carrying a figure that is not in the data.
        """
        return self.grounded and self.review is ReviewState.APPROVED

    def status_label(self) -> str:
        ground = "GROUNDED" if self.grounded else "BLOCKED"
        return f"{ground} · {self.review.value.upper()}"


class ReportPipeline:
    """End-to-end generation for one dataset and one report type."""

    def __init__(
        self,
        dataset_path: str,
        report_type: str = "pader",
        product: str = "bisoprolol",
        provider: str = "groq",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        allow_fallback: bool = True,
    ):
        self.dataset_path = dataset_path
        self.config: ReportConfig = load_report_config(report_type)
        self.product: Dict[str, Any] = load_product_config(product)

        # --- data -------------------------------------------------------------------
        frame = load_icsr_dataset(dataset_path)
        self.validation = validate_icsr_dataset(frame)
        self.validation.raise_if_fatal()
        self.raw_df, self.case_df = split_frames(frame)

        # --- analyses: only what this report type asked for --------------------------
        results = registry.resolve(
            self.config.required_analyses, self.raw_df, self.case_df, self.product
        )

        self.router = LLMRouter(provider, api_key, model, allow_fallback=allow_fallback)
        self.packet = EvidencePacket(
            results=results,
            provenance=Provenance(
                dataset_path=dataset_path,
                dataset_sha256=dataset_fingerprint(dataset_path),
                analysis_sha256=analysis_fingerprint(results),
                report_type=self.config.report_type,
                config_version=self.config.config_version,
                prompt_version=self.config.prompt_version,
                model=self.router.model,
                provider=self.router.requested,
            ),
        )

        self.sections: Dict[str, Section] = {
            s.id: Section(config=s) for s in self.config.sections
        }

    # -- evidence ---------------------------------------------------------------------

    def scoped_evidence(self, section_id: str) -> Dict[str, Any]:
        return self.packet.scope(self.config.section(section_id).requires_analysis)

    def ledger_for(self, section_id: str) -> FactLedger:
        return FactLedger(self.scoped_evidence(section_id))

    def prompt_preview(self, section_id: str) -> str:
        section = self.config.section(section_id)
        return preview(self.config, section, self.scoped_evidence(section_id))

    # -- generation -------------------------------------------------------------------

    def generate_section(self, section_id: str, custom_instruction: Optional[str] = None) -> Section:
        section = self.sections[section_id]
        evidence = self.scoped_evidence(section_id)

        result = self.router.generate(
            task=build_task(section.config, custom_instruction),
            system_instruction=build_system_instruction(self.config, section.config),
            evidence=evidence,
        )

        section.text = result.text
        section.provider = result.provider
        section.model = result.model
        section.fell_back = result.fell_back
        section.error = result.error
        section.review = ReviewState.PENDING
        section.grounding = verify_section(
            section_id, result.text, FactLedger(evidence), self.config.citation_patterns
        )

        log.info("%s: %s", section_id, section.grounding.summary())
        return section

    def generate_all(self, custom: Optional[Dict[str, str]] = None) -> Dict[str, Section]:
        custom = custom or {}
        for section_config in self.config.sections:
            self.generate_section(section_config.id, custom.get(section_config.id))
        return self.sections

    # -- human review ------------------------------------------------------------------

    def revise_section(self, section_id: str, text: str, note: str = "") -> Section:
        """Accept a reviewer edit and re-verify it. Edited prose is checked like generated prose."""
        section = self.sections[section_id]
        section.text = text
        section.provider = "human"
        section.reviewer_note = note
        section.review = ReviewState.PENDING
        section.grounding = verify_section(
            section_id, text, self.ledger_for(section_id), self.config.citation_patterns
        )
        return section

    def set_review(self, section_id: str, state: ReviewState, note: str = "") -> Section:
        section = self.sections[section_id]
        if state is ReviewState.APPROVED and not section.grounded:
            raise ValueError(
                f"Section '{section_id}' failed grounding and cannot be approved. "
                f"{section.grounding.summary() if section.grounding else ''}"
            )
        section.review = state
        if note:
            section.reviewer_note = note
        return section

    def approve_all_grounded(self) -> List[str]:
        """
        Bulk-approve every section that passed grounding.

        Convenience for unattended runs and demos. It is deliberately *not* the default: an
        unattended report leaves every section pending, and the export refuses.
        """
        approved = []
        for section_id, section in self.sections.items():
            if section.grounded:
                section.review = ReviewState.APPROVED
                approved.append(section_id)
        return approved

    # -- verdicts -----------------------------------------------------------------------

    def grounding_summary(self) -> Dict[str, Any]:
        return verify_report({
            sid: s.grounding for sid, s in self.sections.items() if s.grounding
        })

    def blocked_sections(self) -> List[str]:
        return [sid for sid, s in self.sections.items() if s.text and not s.grounded]

    def pending_sections(self) -> List[str]:
        return [sid for sid, s in self.sections.items() if s.review is ReviewState.PENDING]

    def ready_to_export(self) -> bool:
        return bool(self.sections) and all(s.exportable for s in self.sections.values())
