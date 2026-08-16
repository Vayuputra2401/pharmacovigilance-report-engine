"""
Prompt assembly.

The split between what is fixed and what is assembled per call:

  system instruction  = report preamble (role, register, invariant rules)
                      + this section's instruction (what this section must contain)
  evidence            = only the analyses this section declared
  task                = one line naming the section to write

Nothing else is sent. In particular the raw dataset is never sent, no other section's evidence is
sent, and no numeric literal appears anywhere in a prompt — every figure the model can use reaches
it through the evidence packet, which means every figure it writes is checkable.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from pader.config.settings import ReportConfig, SectionConfig


def build_system_instruction(report: ReportConfig, section: SectionConfig) -> str:
    """Report-wide preamble plus this section's specific instruction."""
    parts = [report.system_preamble.strip(), "", f"SECTION: {section.title}", section.instruction.strip()]

    if report.scope_exclusions:
        parts += [
            "",
            "Elements outside the scope of the supplied data for this report type:",
            *(f"- {item}" for item in report.scope_exclusions),
        ]

    return "\n".join(p for p in parts if p is not None).strip()


def build_task(section: SectionConfig, custom_instruction: Optional[str] = None) -> str:
    """The user-turn message. Deliberately thin — the substance is in the system instruction."""
    task = f"Write the section titled '{section.title}' using only the evidence packet supplied."
    if custom_instruction and custom_instruction.strip():
        task += f"\n\nAdditional reviewer instruction for this run: {custom_instruction.strip()}"
    return task


def preview(report: ReportConfig, section: SectionConfig, evidence: Dict[str, Any]) -> str:
    """
    The exact assembled context for a section, for inspection in the review UI and in PROMPTS.md.

    Being able to show precisely what the model saw is part of the audit trail, not a debug aid.
    """
    import json

    return (
        f"===== SYSTEM =====\n{build_system_instruction(report, section)}\n\n"
        f"===== EVIDENCE (scoped: {', '.join(section.requires_analysis)}) =====\n"
        f"{json.dumps(evidence, indent=2, default=str)}\n\n"
        f"===== TASK =====\n{build_task(section)}\n"
    )
