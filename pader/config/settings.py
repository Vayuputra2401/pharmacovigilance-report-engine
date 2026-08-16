"""
Paths, defaults and config loading.

Report structure, section instructions and product metadata are data. This module locates and
loads them; it does not encode any of them.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Pattern

import yaml

try:                                        # optional convenience, not a hard dependency
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:                         # pragma: no cover
    pass

PACKAGE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(PACKAGE_DIR)

CONFIG_DIR = os.path.join(PACKAGE_DIR, "config")
REPORTS_DIR = os.path.join(CONFIG_DIR, "reports")
PRODUCTS_DIR = os.path.join(CONFIG_DIR, "products")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "outputs")

DEFAULT_PROVIDER = os.environ.get("PADER_PROVIDER", "groq")
DEFAULT_MODEL = os.environ.get("PADER_MODEL", "llama-3.3-70b-versatile")
DEFAULT_REPORT_TYPE = "pader"
DEFAULT_PRODUCT = "bisoprolol"

NOT_SUPPLIED = "Not supplied"


class ConfigError(ValueError):
    """Raised when a report or product configuration is missing or malformed."""


@dataclass
class SectionConfig:
    id: str
    title: str
    requires_analysis: List[str]
    instruction: str
    description: str = ""

    def __post_init__(self) -> None:
        if not self.instruction.strip():
            raise ConfigError(f"Section '{self.id}' has no instruction.")
        if not self.requires_analysis:
            raise ConfigError(
                f"Section '{self.id}' declares no requires_analysis. A section with no evidence "
                "has nothing to be grounded against."
            )


@dataclass
class ReportConfig:
    report_type: str
    full_name: str
    regulatory_framework: str
    config_version: str
    prompt_version: str
    system_preamble: str
    sections: List[SectionConfig]
    citation_patterns: List[Pattern] = field(default_factory=list)
    scope_exclusions: List[str] = field(default_factory=list)
    source_path: str = ""

    @property
    def required_analyses(self) -> List[str]:
        """Union of everything the sections need — what the pipeline computes, and no more."""
        seen: Dict[str, None] = {}
        for section in self.sections:
            for name in section.requires_analysis:
                seen[name] = None
        return list(seen)

    def section(self, section_id: str) -> SectionConfig:
        for s in self.sections:
            if s.id == section_id:
                return s
        raise ConfigError(
            f"Unknown section '{section_id}'. Available: {[s.id for s in self.sections]}"
        )


def available_report_types() -> List[str]:
    if not os.path.isdir(REPORTS_DIR):
        return []
    return sorted(f[:-5] for f in os.listdir(REPORTS_DIR) if f.endswith(".yaml"))


def available_products() -> List[str]:
    if not os.path.isdir(PRODUCTS_DIR):
        return []
    return sorted(f[:-5] for f in os.listdir(PRODUCTS_DIR) if f.endswith(".yaml"))


def _read_yaml(path: str, kind: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        raise ConfigError(f"{kind} config not found: {path}")
    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ConfigError(f"{kind} config is not a mapping: {path}")
    return data


def load_report_config(name: str = DEFAULT_REPORT_TYPE) -> ReportConfig:
    """Load a report type by name (e.g. 'pader', 'psur') or by explicit path."""
    path = name if os.path.isabs(name) or name.endswith(".yaml") else os.path.join(REPORTS_DIR, f"{name}.yaml")
    data = _read_yaml(path, "Report")

    raw_sections = data.get("sections") or []
    if not raw_sections:
        raise ConfigError(f"Report config '{name}' defines no sections.")

    sections = [
        SectionConfig(
            id=s["id"],
            title=s["title"],
            requires_analysis=list(s.get("requires_analysis") or []),
            instruction=s.get("instruction", ""),
            description=s.get("description", ""),
        )
        for s in raw_sections
    ]

    return ReportConfig(
        report_type=data.get("report_type", name.upper()),
        full_name=data.get("full_name", data.get("report_type", name.upper())),
        regulatory_framework=data.get("regulatory_framework", NOT_SUPPLIED),
        config_version=str(data.get("config_version", "0")),
        prompt_version=data.get("prompt_version", "unversioned"),
        system_preamble=data.get("system_preamble", "").strip(),
        sections=sections,
        citation_patterns=[
            re.compile(p, re.IGNORECASE | re.MULTILINE)
            for p in (data.get("citation_patterns") or [])
        ],
        scope_exclusions=list(data.get("scope_exclusions") or []),
        source_path=path,
    )


def load_product_config(name: str = DEFAULT_PRODUCT) -> Dict[str, Any]:
    """Load product metadata, normalising missing values to the 'Not supplied' sentinel."""
    path = name if os.path.isabs(name) or name.endswith(".yaml") else os.path.join(PRODUCTS_DIR, f"{name}.yaml")
    data = _read_yaml(path, "Product")
    return {k: (NOT_SUPPLIED if v is None else v) for k, v in data.items()}


def resolve_dataset(path: Optional[str]) -> str:
    """Resolve a dataset argument to an existing file, with a useful error if it is missing."""
    if path and os.path.exists(path):
        return os.path.abspath(path)
    if path:
        raise ConfigError(f"Dataset not found: {path}")

    candidates = (
        [os.path.join(DATA_DIR, f) for f in sorted(os.listdir(DATA_DIR))]
        if os.path.isdir(DATA_DIR) else []
    )
    csvs = [c for c in candidates if c.endswith(".csv")]
    if not csvs:
        raise ConfigError(
            f"No dataset given and no CSV found in {DATA_DIR}. "
            "Pass --dataset /path/to/icsr.csv"
        )
    return csvs[0]
