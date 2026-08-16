"""
Schema validation.

Runs before any analysis. Distinguishes *fatal* problems (required field absent — the pipeline
cannot proceed) from *observations* (optional field absent — some analysis will be unavailable and
the report must say so).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

import pandas as pd

REQUIRED_COLUMNS = ("safetyreportid", "serious", "receivedate", "patient_reaction_reactionmeddrapt")

OPTIONAL_COLUMNS = {
    "occurcountry": "geographic distribution",
    "patient_patientsex": "sex distribution",
    "patient_patientonsetage": "age banding",
    "patient_reaction_reactionoutcome": "outcome distribution",
    "primarysource_qualification": "reporter qualification breakdown",
    "fulfillexpeditecriteria": "15-day alert identification",
}


class DatasetValidationError(ValueError):
    """Raised when a dataset is missing a field the pipeline cannot proceed without."""


@dataclass
class ValidationReport:
    ok: bool
    total_rows: int
    unique_cases: int
    missing_required: List[str] = field(default_factory=list)
    unavailable_analyses: List[str] = field(default_factory=list)
    null_counts: Dict[str, int] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok,
            "total_rows": self.total_rows,
            "unique_cases": self.unique_cases,
            "missing_required": self.missing_required,
            "unavailable_analyses": self.unavailable_analyses,
            "null_counts": self.null_counts,
        }

    def raise_if_fatal(self) -> None:
        if not self.ok:
            raise DatasetValidationError(
                "Dataset is missing required column(s): " + ", ".join(self.missing_required)
            )


def validate_icsr_dataset(df: pd.DataFrame) -> ValidationReport:
    """Check the frame against the schema the analyses depend on."""
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    unavailable = [
        f"{label} (column '{col}' absent)"
        for col, label in OPTIONAL_COLUMNS.items()
        if col not in df.columns
    ]
    return ValidationReport(
        ok=not missing,
        total_rows=int(len(df)),
        unique_cases=int(df["safetyreportid"].nunique()) if "safetyreportid" in df.columns else int(len(df)),
        missing_required=missing,
        unavailable_analyses=unavailable,
        null_counts={c: int(df[c].isna().sum()) for c in df.columns if df[c].isna().any()},
    )
