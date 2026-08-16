"""
Core deterministic safety analyses.

Every number that reaches the report is computed here, in pandas. The LLM performs no arithmetic;
it selects, orders and narrates what these functions produce.

Two counting units are used, and each analysis states which it uses:

  case-level      one row per `safetyreportid` (1,024 for the reference dataset)
  reaction-level  one row per reported reaction (a case with 3 PTs contributes 3)

Mixing them silently is the most common way an aggregate safety table becomes wrong, so the unit
is carried in the output and rendered in the report.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

import pandas as pd

from pader.analysis.registry import AnalysisContext, analysis

# Sentinel values that appear in the PT column but are not MedDRA Preferred Terms. Counting these
# as reactions puts "Unknown" at the top of the frequency ranking.
NON_PT_SENTINELS = {"unknown", "nan", "none", "", "n/a", "na", "not specified", "unspecified"}

SERIOUS_TRUE = {"serious", "yes", "1", "true", "y"}
FLAG_TRUE = {"yes", "1", "true", "y"}


def _split_pts(value: Any) -> List[str]:
    """Split a comma-joined PT cell into individual Preferred Terms, dropping sentinels."""
    text = str(value or "").strip()
    if text.lower() in NON_PT_SENTINELS:
        return []
    return [
        pt.strip() for pt in text.split(",")
        if pt.strip() and pt.strip().lower() not in NON_PT_SENTINELS
    ]


@analysis("summary_stats")
def summary_stats(ctx: AnalysisContext) -> Dict[str, Any]:
    """Case volume, seriousness split, expedited count and the observed reporting period."""
    case_df, raw_df = ctx.case_df, ctx.raw_df
    total_cases = int(len(case_df))

    serious = int(case_df["serious"].isin(SERIOUS_TRUE).sum())
    expedited = int(case_df["fulfillexpeditecriteria"].isin(FLAG_TRUE).sum())

    dates = case_df["date_parsed"].dropna()
    if dates.empty:
        start = end = None
    else:
        start = dates.min().strftime("%Y-%m-%d")
        end = dates.max().strftime("%Y-%m-%d")

    return {
        "total_rows": int(len(raw_df)),
        "total_cases": total_cases,
        "serious_cases": serious,
        "non_serious_cases": total_cases - serious,
        "serious_percentage": round(serious / total_cases * 100, 1) if total_cases else 0.0,
        "expedited_15day_alert_cases": expedited,
        "non_expedited_cases": total_cases - expedited,
        "reporting_period_start": start,
        "reporting_period_end": end,
        "_unit": "case-level (deduplicated on safetyreportid)",
    }


@analysis("seriousness_breakdown")
def seriousness_breakdown(ctx: AnalysisContext) -> Dict[str, Any]:
    """ICH E2A seriousness criteria. Flags are independent — a case may meet several."""
    columns = {
        "Death": "seriousnessdeath",
        "Life-threatening": "seriousnesslifethreatening",
        "Hospitalisation": "seriousnesshospitalization",
        "Disabling": "seriousnessdisabling",
        "Congenital anomaly": "seriousnesscongenitalanomali",
        "Other medically important": "seriousnessother",
    }
    counts = {
        label: int(ctx.case_df[col].isin(FLAG_TRUE).sum())
        for label, col in columns.items()
        if col in ctx.case_df.columns
    }
    return {
        "criteria": counts,
        "_unit": "case-level",
        "_note": "Criteria are not mutually exclusive; the sum exceeds the serious case count.",
    }


@analysis("demographics")
def demographics(ctx: AnalysisContext) -> Dict[str, Any]:
    """Sex, age band and country distributions, at case level."""
    case_df = ctx.case_df
    total = len(case_df)

    sex = case_df["patient_patientsex"].astype(str).str.strip().str.lower()
    male = int(sex.isin({"male", "m", "1"}).sum())
    female = int(sex.isin({"female", "f", "2"}).sum())

    ages = case_df["age_num"].dropna()
    countries = (
        case_df["occurcountry"].dropna().astype(str).str.strip()
        .replace({"Eu": "European Union (unspecified)", "eu": "European Union (unspecified)",
                  "EU": "European Union (unspecified)"})
        .str.title().replace({"European Union (Unspecified)": "European Union (unspecified)"})
        .value_counts().to_dict()
    )

    return {
        "sex": {"Male": male, "Female": female, "Unknown": total - male - female},
        "age_groups": {
            "Paediatric (<18)": int((ages < 18).sum()),
            "Adult (18-64)": int(((ages >= 18) & (ages < 65)).sum()),
            "Elderly (65+)": int((ages >= 65).sum()),
            "Not reported": int(total - len(ages)),
        },
        "age_summary": {
            "reported_count": int(len(ages)),
            "median": round(float(ages.median()), 1) if len(ages) else None,
            "min": int(ages.min()) if len(ages) else None,
            "max": int(ages.max()) if len(ages) else None,
        },
        "countries": {k: int(v) for k, v in countries.items()},
        "_unit": "case-level",
        "_note": "Country taken from occurcountry (country of occurrence), not reporter country.",
    }


@analysis("reaction_analysis")
def reaction_analysis(ctx: AnalysisContext, top_n: int = 15) -> Dict[str, Any]:
    """
    MedDRA Preferred Term frequencies at both counting units.

    `by_occurrence` counts every reported reaction. `by_case` counts distinct cases mentioning a
    PT, so one case reporting a PT twice contributes once. Both are published so the report can
    state which it is using rather than leaving the unit implicit.
    """
    raw_df = ctx.raw_df

    occurrences: Counter = Counter()
    serious_occurrences: Counter = Counter()
    case_pt_pairs: set = set()
    dropped = 0

    for _, row in raw_df.iterrows():
        pts = _split_pts(row.get("patient_reaction_reactionmeddrapt"))
        if not pts:
            dropped += 1
            continue
        is_serious = str(row.get("serious", "")).strip().lower() in SERIOUS_TRUE
        case_id = str(row.get("safetyreportid", ""))
        for pt in pts:
            occurrences[pt] += 1
            if is_serious:
                serious_occurrences[pt] += 1
            case_pt_pairs.add((case_id, pt))

    by_case: Counter = Counter(pt for _, pt in case_pt_pairs)
    serious_cases = {
        str(r.get("safetyreportid", ""))
        for _, r in raw_df.iterrows()
        if str(r.get("serious", "")).strip().lower() in SERIOUS_TRUE
    }
    by_case_serious: Counter = Counter(
        pt for case_id, pt in case_pt_pairs if case_id in serious_cases
    )

    return {
        "by_occurrence": dict(occurrences.most_common(top_n)),
        "by_occurrence_serious": dict(serious_occurrences.most_common(top_n)),
        "by_case": dict(by_case.most_common(top_n)),
        "by_case_serious": dict(by_case_serious.most_common(top_n)),
        "total_reaction_occurrences": int(sum(occurrences.values())),
        "distinct_preferred_terms": int(len(occurrences)),
        "distinct_case_pt_pairs": int(len(case_pt_pairs)),
        "rows_without_codeable_pt": int(dropped),
        "_unit": "both — see by_occurrence (reaction-level) and by_case (case-level)",
        # Mandatory disclosures live in the data, not only in the section instruction. A required
        # statement that depends on the model choosing to make it is not a guarantee — this way it
        # survives every generation path, including the deterministic renderer.
        "_note": (
            f"{dropped} rows carried no codeable Preferred Term (sentinel values such as "
            f"'Unknown') and are excluded from PT rankings but retained in case counts. "
            "The source dataset contains no System Organ Class field, so this analysis is "
            "presented at MedDRA Preferred Term level only; no SOC grouping has been inferred and "
            "SOC-level analysis is unavailable."
        ),
        "_soc_available": False,
    }


@analysis("reaction_stratification", depends_on=("reaction_analysis",))
def reaction_stratification(ctx: AnalysisContext, top_n: int = 8) -> Dict[str, Any]:
    """
    Leading Preferred Terms cross-tabulated by age band and by sex.

    Named directly in the reporting guidance ("reactions by age group", "reactions by sex").
    Counted at case level so a case reporting one PT twice contributes once, and restricted to the
    leading terms — a full PT × band matrix is mostly single-case cells that invite reading noise
    as pattern.
    """
    leading = list(ctx.require("reaction_analysis")["by_case"])[:top_n]
    if not leading:
        return {"by_age_band": {}, "by_sex": {}, "_unit": "case-level",
                "_note": "No codeable Preferred Terms available for stratification."}

    def band(age: Any) -> str:
        if pd.isna(age):
            return "Not reported"
        if age < 18:
            return "Paediatric (<18)"
        return "Adult (18-64)" if age < 65 else "Elderly (65+)"

    demographics_by_case = {
        str(r.get("safetyreportid", "")): (
            band(r.get("age_num")),
            str(r.get("patient_patientsex", "")).strip().lower(),
        )
        for _, r in ctx.case_df.iterrows()
    }

    by_age: Dict[str, Counter] = {pt: Counter() for pt in leading}
    by_sex: Dict[str, Counter] = {pt: Counter() for pt in leading}
    seen: set = set()

    for _, row in ctx.raw_df.iterrows():
        case_id = str(row.get("safetyreportid", ""))
        age_band, sex = demographics_by_case.get(case_id, ("Not reported", ""))
        sex_label = {"male": "Male", "m": "Male", "1": "Male",
                     "female": "Female", "f": "Female", "2": "Female"}.get(sex, "Unknown")

        for pt in _split_pts(row.get("patient_reaction_reactionmeddrapt")):
            if pt not in by_age or (case_id, pt) in seen:
                continue
            seen.add((case_id, pt))
            by_age[pt][age_band] += 1
            by_sex[pt][sex_label] += 1

    return {
        "by_age_band": {pt: dict(counts) for pt, counts in by_age.items()},
        "by_sex": {pt: dict(counts) for pt, counts in by_sex.items()},
        "terms_stratified": leading,
        "_unit": "case-level (distinct cases reporting the term)",
        "_note": "Restricted to the leading Preferred Terms by distinct case count. Cell counts "
                 "are small; differences between bands are not tested for significance and "
                 "should not be read as such.",
    }


@analysis("outcomes")
def outcomes(ctx: AnalysisContext) -> Dict[str, Any]:
    """Reported reaction outcomes, at reaction-row level."""
    counts: Counter = Counter()
    for value in ctx.raw_df.get("patient_reaction_reactionoutcome", pd.Series(dtype=str)):
        text = str(value or "").strip().lower()
        if text and text != "nan":
            counts[text] += 1
    return {
        "counts": {k: int(v) for k, v in counts.most_common()},
        "total": int(sum(counts.values())),
        "_unit": "reaction-row level",
    }


@analysis("monthly_trends")
def monthly_trends(ctx: AnalysisContext) -> Dict[str, Any]:
    """Case receipt volume by calendar month."""
    dated = ctx.case_df.dropna(subset=["date_parsed"])
    if dated.empty:
        return {"by_month": {}, "_unit": "case-level"}

    series = dated.set_index("date_parsed").resample("ME").size()
    series.index = series.index.strftime("%Y-%m")
    by_month = {k: int(v) for k, v in series.to_dict().items()}

    values = list(by_month.values())
    peak = max(by_month, key=by_month.get)
    trough = min(by_month, key=by_month.get)

    return {
        "by_month": by_month,
        "months_covered": len(by_month),
        "peak_month": peak,
        "peak_count": by_month[peak],
        "lowest_month": trough,
        "lowest_count": by_month[trough],
        "mean_cases_per_month": round(sum(values) / len(values), 1),
        "_unit": "case-level",
        "_note": "First and last months may be partial; the interval does not align to month "
                 "bounds. A numerical or statistical pattern in reporting volume does not by "
                 "itself constitute a safety signal — reporting rates are affected by awareness, "
                 "publicity and reporting practice, and determination of significance rests with "
                 "a qualified reviewer.",
    }


@analysis("reporters")
def reporters(ctx: AnalysisContext) -> Dict[str, Any]:
    """Primary source reporter qualification distribution."""
    if "primarysource_qualification" not in ctx.case_df.columns:
        return {"counts": {}, "_unit": "case-level", "_note": "Field not present in dataset."}
    counts = (
        ctx.case_df["primarysource_qualification"].dropna()
        .astype(str).str.strip().str.title().value_counts().to_dict()
    )
    return {"counts": {k: int(v) for k, v in counts.items()}, "_unit": "case-level"}


@analysis("alert_cases", depends_on=("summary_stats",))
def alert_cases(ctx: AnalysisContext, sample_size: int = 15) -> Dict[str, Any]:
    """15-day expedited alert cases: totals plus a representative line listing."""
    stats = ctx.require("summary_stats")
    alerts = ctx.case_df[ctx.case_df["fulfillexpeditecriteria"].isin(FLAG_TRUE)]

    fatal = int(alerts["seriousnessdeath"].isin(FLAG_TRUE).sum()) if "seriousnessdeath" in alerts else 0

    listing = [
        {
            "case_id": str(r.get("safetyreportid", "")),
            "country": str(r.get("occurcountry", "")).strip().title(),
            "age": (None if pd.isna(r.get("age_num")) else int(r.get("age_num"))),
            "sex": str(r.get("patient_patientsex", "")).strip().title() or "Unknown",
            "reaction": str(r.get("patient_reaction_reactionmeddrapt", "")).strip(),
            "outcome": str(r.get("patient_reaction_reactionoutcome", "")).strip().title(),
            "received": str(r.get("receivedate", "")).strip(),
        }
        for _, r in alerts.head(sample_size).iterrows()
    ]

    return {
        "alert_case_count": int(len(alerts)),
        "alert_fatal_count": fatal,
        "alert_non_fatal_count": int(len(alerts)) - fatal,
        "non_alert_case_count": stats["total_cases"] - int(len(alerts)),
        "sample_listing": listing,
        "sample_size": len(listing),
        "_unit": "case-level",
        "_note": "Expedited status taken from fulfillexpeditecriteria. Expectedness is not "
                 "determinable without the product label and is therefore not asserted.",
    }


@analysis("case_index", depends_on=("summary_stats",))
def case_index(ctx: AnalysisContext, sample_size: int = 25) -> Dict[str, Any]:
    """Structure of the master line listing, plus a traceable sample of cases."""
    stats = ctx.require("summary_stats")
    fields = [
        "safetyreportid", "receivedate", "occurcountry", "patient_patientonsetage",
        "patient_patientsex", "patient_reaction_reactionmeddrapt", "serious",
        "patient_reaction_reactionoutcome", "primarysource_qualification",
    ]
    listing = [
        {f: ("" if pd.isna(r.get(f)) else str(r.get(f)).strip()) for f in fields}
        for _, r in ctx.case_df.head(sample_size).iterrows()
    ]
    return {
        "indexed_case_count": stats["total_cases"],
        "indexed_row_count": stats["total_rows"],
        "listing_fields": fields,
        "sample_listing": listing,
        "sample_size": len(listing),
        "_unit": "case-level",
        "_note": "Full listing is the source dataset; every aggregate traces to safetyreportid.",
    }


@analysis("safety_actions")
def safety_actions(ctx: AnalysisContext) -> Dict[str, Any]:
    """
    History of safety-related actions.

    No actions dataset is supplied with this exercise. This analysis returns that fact explicitly
    so the report can state it, rather than leaving the section to be filled by the model.
    """
    return {
        "actions_supplied": False,
        "action_count": 0,
        "actions": [],
        "_note": "No history-of-actions data source was supplied for this reporting period. The "
                 "absence of a data source is not evidence that no actions occurred, and no "
                 "actions may be inferred or exemplified.",
    }
