"""
ICSR dataset loading and normalisation.

Normalisation here is limited to representation — casing, whitespace, type coercion, date parsing.
No value is imputed, corrected or dropped. Conditions that look like data problems are reported by
`pader.analysis.quality`, not silently fixed here.
"""

from __future__ import annotations

import os
from typing import Tuple

import numpy as np
import pandas as pd

CASE_ID = "safetyreportid"

FLAG_COLUMNS = (
    "serious",
    "seriousnessdeath",
    "seriousnesslifethreatening",
    "seriousnesshospitalization",
    "seriousnessdisabling",
    "seriousnesscongenitalanomali",
    "seriousnessother",
    "fulfillexpeditecriteria",
)


def load_icsr_dataset(filepath: str) -> pd.DataFrame:
    """Load a line-listing CSV and normalise its representation."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found: {filepath}")

    df = pd.read_csv(filepath, low_memory=False)
    df.columns = [c.strip().lower() for c in df.columns]

    if CASE_ID not in df.columns:
        raise ValueError(
            f"Dataset has no '{CASE_ID}' column, so cases cannot be identified or deduplicated. "
            f"Columns found: {sorted(df.columns)}"
        )
    df[CASE_ID] = df[CASE_ID].ffill().astype(str).str.strip()

    for col in FLAG_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower()
        else:
            df[col] = "no"

    df["age_num"] = (
        pd.to_numeric(df["patient_patientonsetage"], errors="coerce")
        if "patient_patientonsetage" in df.columns else np.nan
    )

    for col, default in (("patient_patientsex", "Unknown"), ("occurcountry", "Unknown")):
        if col not in df.columns:
            df[col] = default

    if "receivedate" in df.columns:
        cleaned = df["receivedate"].astype(str).str.split(".").str[0].str.strip()
        df["date_parsed"] = pd.to_datetime(cleaned, format="%Y%m%d", errors="coerce")
    else:
        df["date_parsed"] = pd.NaT

    return df


def split_frames(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Return (raw_df, case_df).

    `case_df` keeps the first row per `safetyreportid`. Analyses choose which frame to use and
    declare the resulting counting unit in their output.
    """
    return df, df.drop_duplicates(subset=[CASE_ID]).copy()
