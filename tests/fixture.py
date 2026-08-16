"""
Synthetic ICSR fixture.

The tests build their own dataset rather than depending on the exercise CSV, so the suite runs on a
clean checkout and no case data has to ship with the code. The fixture deliberately reproduces the
awkward shapes found in real line listings: multi-reaction cases, comma-joined Preferred Terms,
'Unknown' sentinels in the PT column, missing ages, and a case that is serious without meeting
expedited criteria.
"""

from __future__ import annotations

import csv
import os
import tempfile
from typing import List

COLUMNS = [
    "safetyreportid", "occurcountry", "serious", "seriousnessdeath",
    "seriousnesslifethreatening", "seriousnesshospitalization", "seriousnessdisabling",
    "seriousnesscongenitalanomali", "seriousnessother", "receivedate",
    "fulfillexpeditecriteria", "primarysource_qualification", "patient_patientonsetage",
    "patient_patientsex", "patient_reaction_reactionmeddrapt", "patient_reaction_reactionoutcome",
]


def _row(case_id, country, date, age, sex, pt, outcome, *,
         expedite="yes", death="no", hosp="no", qual="physician") -> List[str]:
    return [
        case_id, country, "serious", death, "no", hosp, "no", "no", "yes",
        date, expedite, qual, age, sex, pt, outcome,
    ]


ROWS: List[List[str]] = [
    _row("90000001", "united kingdom", "20250115", "71", "female",
         "Acute kidney injury", "recovered/resolved", hosp="yes"),
    # Same case, second reaction row — exercises case vs reaction counting.
    _row("90000001", "united kingdom", "20250115", "71", "female",
         "Hypotension", "recovering/resolving", hosp="yes"),
    _row("90000002", "france", "20250203", "64", "male",
         "Bradycardia,Dizziness", "recovered/resolved"),
    _row("90000003", "italy", "20250311", "82", "male",
         "Acute kidney injury", "fatal", death="yes"),
    # Sentinel PT — must be excluded from rankings but retained in case counts.
    _row("90000004", "eu", "20250405", "", "unknown", "Unknown", "unknown"),
    _row("90000005", "canada", "20250519", "45", "female",
         "Fatigue", "not recovered/not resolved/ongoing", qual="pharmacist"),
    _row("90000006", "spain", "20250622", "77", "female",
         "Acute kidney injury,Hypotension", "recovering/resolving", hosp="yes"),
    # Serious but not expedited — exercises the divergence finding.
    _row("90000007", "germany", "20250714", "58", "male",
         "Drug ineffective", "unknown", expedite="no", qual="consumer or non-health professional"),
    _row("90000008", "united kingdom", "20250830", "16", "male",
         "Dizziness", "recovered/resolved"),
    _row("90000009", "france", "20250908", "", "female", "Unknown", "unknown"),
    _row("90000010", "italy", "20251012", "69", "female",
         "Hypotension,Fatigue,Bradycardia", "recovering/resolving",
         qual="other health professional"),
]


def write_fixture_csv(directory: str | None = None) -> str:
    """Write the fixture to a CSV and return its path."""
    directory = directory or tempfile.mkdtemp(prefix="pader-fixture-")
    path = os.path.join(directory, "synthetic_icsr_fixture.csv")
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        writer.writerows(ROWS)
    return path


# Values the tests assert against, derived by hand from ROWS above.
EXPECTED = {
    "total_rows": 11,
    "total_cases": 10,
    "serious_cases": 10,
    "non_serious_cases": 0,
    "expedited_cases": 9,
    "acute_kidney_injury_by_case": 3,
    "acute_kidney_injury_by_occurrence": 3,
    "hypotension_by_occurrence": 3,
    "rows_without_codeable_pt": 2,
    "period_start": "2025-01-15",
    "period_end": "2025-10-12",
}
