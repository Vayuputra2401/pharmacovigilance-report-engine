"""
Data-quality findings.

An aggregate safety report is only as good as the line listing under it. This analysis inspects
the dataset for conditions a reviewer needs to know about — fields with no variance, uncodeable
reactions, missing demographics, internal disagreements between related flags — and emits them as
structured findings.

The point is adjudication, not correction. Nothing here silently repairs the data; each finding is
surfaced in the report so a qualified reviewer decides what it means.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from pader.analysis.core import FLAG_TRUE, SERIOUS_TRUE, _split_pts
from pader.analysis.registry import AnalysisContext, analysis

INFO, WARNING = "info", "warning"


def _finding(code: str, severity: str, summary: str, detail: str) -> Dict[str, str]:
    return {"code": code, "severity": severity, "summary": summary, "detail": detail}


@analysis("data_quality", depends_on=("summary_stats",))
def data_quality(ctx: AnalysisContext) -> Dict[str, Any]:
    """Structured data-quality findings for reviewer adjudication."""
    stats = ctx.require("summary_stats")
    raw_df, case_df = ctx.raw_df, ctx.case_df
    findings: List[Dict[str, str]] = []

    total_cases = stats["total_cases"]

    # --- Seriousness field variance -------------------------------------------------
    serious_values = sorted(set(case_df["serious"].astype(str).str.strip().str.lower()))
    if len(serious_values) == 1:
        findings.append(_finding(
            "SERIOUS_NO_VARIANCE", WARNING,
            f"The `serious` field has a single value across all {total_cases} cases.",
            f"Every case is classified '{serious_values[0]}', giving "
            f"{stats['serious_cases']} serious and {stats['non_serious_cases']} non-serious. "
            "This report presents the value computed from the data. A reviewer should confirm "
            "whether the field is fully populated at source, since a seriousness field with no "
            "variance cannot discriminate and any 'serious vs non-serious' comparison derived "
            "from it is uninformative.",
        ))

    # --- Seriousness vs expedited disagreement ---------------------------------------
    serious_mask = case_df["serious"].isin(SERIOUS_TRUE)
    expedite_mask = case_df["fulfillexpeditecriteria"].isin(FLAG_TRUE)
    serious_not_expedited = int((serious_mask & ~expedite_mask).sum())
    expedited_not_serious = int((~serious_mask & expedite_mask).sum())

    if serious_not_expedited or expedited_not_serious:
        findings.append(_finding(
            "SERIOUS_EXPEDITE_DIVERGENCE", INFO,
            f"{serious_not_expedited + expedited_not_serious} case(s) where seriousness and "
            "expedited status disagree.",
            f"{serious_not_expedited} case(s) flagged serious but not meeting expedite criteria; "
            f"{expedited_not_serious} case(s) meeting expedite criteria but not flagged serious. "
            "Divergence is expected in spontaneous data — expedited reporting depends on "
            "expectedness as well as seriousness — but the counts are reported separately here "
            "rather than treated as one population.",
        ))

    # --- Uncodeable reactions ---------------------------------------------------------
    uncodeable = int(sum(1 for _, r in raw_df.iterrows()
                         if not _split_pts(r.get("patient_reaction_reactionmeddrapt"))))
    if uncodeable:
        findings.append(_finding(
            "UNCODEABLE_REACTION_TERMS", WARNING,
            f"{uncodeable} of {len(raw_df)} reaction rows carry no codeable Preferred Term.",
            "These rows hold sentinel values (for example 'Unknown') rather than a MedDRA "
            "Preferred Term. They are excluded from PT frequency rankings — counting them would "
            "place 'Unknown' at the top of the reaction table — but the underlying cases remain "
            "in all case-level counts.",
        ))

    # --- Missing onset age ------------------------------------------------------------
    missing_age = int(case_df["age_num"].isna().sum())
    if missing_age:
        findings.append(_finding(
            "MISSING_ONSET_AGE", INFO,
            f"Patient onset age is absent for {missing_age} of {total_cases} cases "
            f"({missing_age / total_cases * 100:.1f}%).",
            "Age bands are computed from patient_patientonsetage. Cases without a reported age "
            "are shown as 'Not reported' rather than imputed or dropped.",
        ))

    # --- Multi-reaction cases ---------------------------------------------------------
    extra_rows = len(raw_df) - total_cases
    if extra_rows > 0:
        findings.append(_finding(
            "MULTI_REACTION_CASES", INFO,
            f"{len(raw_df)} rows resolve to {total_cases} unique cases.",
            f"{extra_rows} additional row(s) arise from cases reporting more than one reaction. "
            "Case-level figures deduplicate on safetyreportid; reaction-level figures do not. "
            "Every table in this report states which unit it uses.",
        ))

    # --- Absent reference fields ------------------------------------------------------
    for column, label, consequence in [
        ("primarysource_reportercountry", "reporter country",
         "Geographic distribution is reported from country of occurrence only."),
        ("patient_patientagegroup", "coarse age group",
         "Age bands are derived from the numeric onset age field."),
    ]:
        if column not in raw_df.columns:
            findings.append(_finding(
                f"FIELD_ABSENT_{column.upper()}", INFO,
                f"Field `{column}` ({label}) is not present in the dataset.",
                consequence,
            ))

    counts = {"warning": sum(f["severity"] == WARNING for f in findings),
              "info": sum(f["severity"] == INFO for f in findings)}

    return {
        "findings": findings,
        "finding_count": len(findings),
        "severity_counts": counts,
        "_note": "Findings are raised for reviewer adjudication. No value in this dataset has "
                 "been altered, imputed or corrected by this system.",
    }
