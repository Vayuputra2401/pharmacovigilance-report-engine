# Periodic Adverse Drug Experience Report

| Field | Value |
| --- | --- |
| Report type | Periodic Adverse Drug Experience Report (PADER) |
| Regulatory framework | US FDA 21 CFR 314.80(c)(2) |
| Product | Bisoprolol |
| Active substance | Bisoprolol fumarate |
| Application number | Not supplied |
| Marketing authorisation holder | Not supplied |
| Reporting interval | 2024-12-27 to 2025-12-26 |
| Cases in interval | 1,024 |
| Source rows | 1,068 |

*Interval boundaries are the earliest and latest receipt dates observed in the dataset. Fields shown as "Not supplied" are absent from both the dataset and the product configuration and have not been inferred.*

---

## Report Provenance and Verification

| Attribute | Value |
| --- | --- |
| Source dataset | `Bisoprolol_icsr_sample_1068rows.csv` |
| Dataset digest | `sha256:74b6d9243e3e1006` |
| Analysis digest | `sha256:1894b0ffaa599ff4` |
| Report config | `PADER` v2.0 |
| Prompt version | `v2.0-pader` |
| Generation provider | `offline` |
| Model | `deterministic-renderer` |
| Generated | 2026-08-16T18:24:21+05:30 |

**Grounding verdict**

| Check | Result |
| --- | --- |
| Overall status | **PASS** |
| Numerals resolved to evidence | 602 of 602 |
| Sections failing grounding | none |
| Forbidden assertions detected | 0 |

Every numeral in the narrative below was extracted and resolved against the evidence packet supplied to the section that contains it. A numeral that cannot be resolved blocks its section from export; it is not reported as a percentage score.

---

## 1. Reporting Period and Report Identification

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 13/13 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Summary stats

Total rows: 1,068[^F001]; Total cases: 1,024[^F002]; Serious cases: 1,024; Non serious cases: 0[^F003]; Serious percentage: 100[^F004]; Expedited 15-day alert cases: 1,023[^F005]; Non expedited cases: 1[^F006]; Reporting period start: 2024-12-27; Reporting period end: 2025-12-26.

*Counting unit: case-level (deduplicated on safetyreportid)*

---

## 2. Narrative Summary and Analysis

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 117/117 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Summary stats

Total rows: 1,068[^F001]; Total cases: 1,024[^F007]; Serious cases: 1,024; Non serious cases: 0[^F003]; Serious percentage: 100[^F004]; Expedited 15-day alert cases: 1,023[^F005]; Non expedited cases: 1[^F008]; Reporting period start: 2024-12-27[^F009]; Reporting period end: 2025-12-26.

*Counting unit: case-level (deduplicated on safetyreportid)*

### Seriousness breakdown

**Criteria**

| Item | Value |
| --- | --- |
| Death | 67 |
| Life-threatening | 105 |
| Hospitalisation | 480 |
| Disabling | 43 |
| Congenital anomaly | 7 |
| Other medically important | 905 |

*Counting unit: case-level*

*Note: Criteria are not mutually exclusive; the sum exceeds the serious case count.*

### Demographics

**Sex**

| Item | Value |
| --- | --- |
| Male | 493 |
| Female | 503 |
| Unknown | 28 |

**Age groups**

| Item | Value |
| --- | --- |
| Paediatric (<18) | 13 |
| Adult (18-64) | 243 |
| Elderly (65+) | 664 |
| Not reported | 104 |

**Age summary**

| Item | Value |
| --- | --- |
| Reported count | 920 |
| Median | 73 |
| Min | 1 |
| Max | 800 |

**Countries**

| Item | Value |
| --- | --- |
| European union (unspecified) | 328 |
| United kingdom | 278 |
| France | 187 |
| Canada | 56 |
| Italy | 52 |
| Germany | 39 |
| Spain | 26 |
| Poland | 21 |
| Portugal | 9 |
| Belgium | 4 |
| United | 4 |
| United states | 3 |
| Ie | 3 |
| Sweden | 2 |
| Sa | 2 |
| … | 7 further entries not shown |

*Counting unit: case-level*

*Note: Country taken from occurcountry (country of occurrence), not reporter country.*

### Reaction analysis

Total reaction occurrences: 3,690[^F038]; Distinct preferred terms: 1,140[^F039]; Distinct case pt pairs: 3,358[^F040]; Rows without codeable pt: 172.

**By occurrence**

| Item | Value |
| --- | --- |
| Acute kidney injury | 72 |
| Drug ineffective | 51 |
| Hypotension | 46 |
| Drug interaction | 44 |
| Dizziness | 40 |
| Bradycardia | 38 |
| Dyspnoea | 38 |
| Fatigue | 35 |
| Off label use | 33 |
| Diarrhoea | 32 |
| 1 | 32 |
| Fall | 31 |
| Condition aggravated | 30 |
| Medication error | 27 |
| Asthenia | 27 |

**By occurrence serious**

| Item | Value |
| --- | --- |
| Acute kidney injury | 72 |
| Drug ineffective | 51 |
| Hypotension | 46 |
| Drug interaction | 44 |
| Dizziness | 40 |
| Bradycardia | 38 |
| Dyspnoea | 38 |
| Fatigue | 35 |
| Off label use | 33 |
| Diarrhoea | 32 |
| 1 | 32 |
| Fall | 31 |
| Condition aggravated | 30 |
| Medication error | 27 |
| Asthenia | 27 |

**By case**

| Item | Value |
| --- | --- |
| Acute kidney injury | 71 |
| Drug ineffective | 45 |
| Hypotension | 44 |
| Drug interaction | 42 |
| Dyspnoea | 37 |
| Bradycardia | 36 |
| Dizziness | 36 |
| Fatigue | 33 |
| Off label use | 30 |
| Diarrhoea | 29 |
| Fall | 29 |
| Condition aggravated | 27 |
| Medication error | 25 |
| Asthenia | 25 |
| Hypokalaemia | 25 |

**By case serious**

| Item | Value |
| --- | --- |
| Acute kidney injury | 71 |
| Drug ineffective | 45 |
| Hypotension | 44 |
| Drug interaction | 42 |
| Dyspnoea | 37 |
| Bradycardia | 36 |
| Dizziness | 36 |
| Fatigue | 33 |
| Off label use | 30 |
| Diarrhoea | 29 |
| Fall | 29 |
| Condition aggravated | 27 |
| Medication error | 25 |
| Asthenia | 25 |
| Hypokalaemia | 25 |

*Counting unit: both — see by_occurrence (reaction-level) and by_case (case-level)*

*Note: 172[^F041] rows carried no codeable Preferred Term (sentinel values such as 'Unknown') and are excluded from PT rankings but retained in case counts. The source dataset contains no System Organ Class field, so this analysis is presented at MedDRA Preferred Term level only; no SOC grouping has been inferred and SOC-level analysis is unavailable.*

---

## 3. Summary Analysis of Cases

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 54/54 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Summary stats

Total rows: 1,068[^F001]; Total cases: 1,024[^F060]; Serious cases: 1,024; Non serious cases: 0[^F003]; Serious percentage: 100[^F004]; Expedited 15-day alert cases: 1,023[^F005]; Non expedited cases: 1[^F061]; Reporting period start: 2024-12-27; Reporting period end: 2025-12-26.

*Counting unit: case-level (deduplicated on safetyreportid)*

### Seriousness breakdown

**Criteria**

| Item | Value |
| --- | --- |
| Death | 67 |
| Life-threatening | 105 |
| Hospitalisation | 480 |
| Disabling | 43 |
| Congenital anomaly | 7 |
| Other medically important | 905 |

*Counting unit: case-level*

*Note: Criteria are not mutually exclusive; the sum exceeds the serious case count.*

### Demographics

**Sex**

| Item | Value |
| --- | --- |
| Male | 493 |
| Female | 503 |
| Unknown | 28 |

**Age groups**

| Item | Value |
| --- | --- |
| Paediatric (<18) | 13 |
| Adult (18-64) | 243 |
| Elderly (65+) | 664 |
| Not reported | 104 |

**Age summary**

| Item | Value |
| --- | --- |
| Reported count | 920 |
| Median | 73 |
| Min | 1 |
| Max | 800 |

**Countries**

| Item | Value |
| --- | --- |
| European union (unspecified) | 328 |
| United kingdom | 278 |
| France | 187 |
| Canada | 56 |
| Italy | 52 |
| Germany | 39 |
| Spain | 26 |
| Poland | 21 |
| Portugal | 9 |
| Belgium | 4 |
| United | 4 |
| United states | 3 |
| Ie | 3 |
| Sweden | 2 |
| Sa | 2 |
| … | 7 further entries not shown |

*Counting unit: case-level*

*Note: Country taken from occurcountry (country of occurrence), not reporter country.*

### Reporters

**Counts**

| Item | Value |
| --- | --- |
| Physician | 493 |
| Pharmacist | 255 |
| Other health professional | 161 |
| Consumer or non-health professional | 115 |

*Counting unit: case-level*

---

## 4. Reaction and Adverse Event Analysis

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 146/146 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Reaction analysis

Total reaction occurrences: 3,690[^F038]; Distinct preferred terms: 1,140[^F039]; Distinct case pt pairs: 3,358[^F040]; Rows without codeable pt: 172.

**By occurrence**

| Item | Value |
| --- | --- |
| Acute kidney injury | 72 |
| Drug ineffective | 51 |
| Hypotension | 46 |
| Drug interaction | 44 |
| Dizziness | 40 |
| Bradycardia | 38 |
| Dyspnoea | 38 |
| Fatigue | 35 |
| Off label use | 33 |
| Diarrhoea | 32 |
| 1 | 32 |
| Fall | 31 |
| Condition aggravated | 30 |
| Medication error | 27 |
| Asthenia | 27 |

**By occurrence serious**

| Item | Value |
| --- | --- |
| Acute kidney injury | 72 |
| Drug ineffective | 51 |
| Hypotension | 46 |
| Drug interaction | 44 |
| Dizziness | 40 |
| Bradycardia | 38 |
| Dyspnoea | 38 |
| Fatigue | 35 |
| Off label use | 33 |
| Diarrhoea | 32 |
| 1 | 32 |
| Fall | 31 |
| Condition aggravated | 30 |
| Medication error | 27 |
| Asthenia | 27 |

**By case**

| Item | Value |
| --- | --- |
| Acute kidney injury | 71 |
| Drug ineffective | 45 |
| Hypotension | 44 |
| Drug interaction | 42 |
| Dyspnoea | 37 |
| Bradycardia | 36 |
| Dizziness | 36 |
| Fatigue | 33 |
| Off label use | 30 |
| Diarrhoea | 29 |
| Fall | 29 |
| Condition aggravated | 27 |
| Medication error | 25 |
| Asthenia | 25 |
| Hypokalaemia | 25 |

**By case serious**

| Item | Value |
| --- | --- |
| Acute kidney injury | 71 |
| Drug ineffective | 45 |
| Hypotension | 44 |
| Drug interaction | 42 |
| Dyspnoea | 37 |
| Bradycardia | 36 |
| Dizziness | 36 |
| Fatigue | 33 |
| Off label use | 30 |
| Diarrhoea | 29 |
| Fall | 29 |
| Condition aggravated | 27 |
| Medication error | 25 |
| Asthenia | 25 |
| Hypokalaemia | 25 |

*Counting unit: both — see by_occurrence (reaction-level) and by_case (case-level)*

*Note: 172[^F041] rows carried no codeable Preferred Term (sentinel values such as 'Unknown') and are excluded from PT rankings but retained in case counts. The source dataset contains no System Organ Class field, so this analysis is presented at MedDRA Preferred Term level only; no SOC grouping has been inferred and SOC-level analysis is unavailable.*

### Reaction stratification

**By age band**

| Item | Value |
| --- | --- |
| Acute kidney injury | {'Elderly (65+)': 53, 'Adult (18-64)': 16, 'Not reported': 2} |
| Drug ineffective | {'Adult (18-64)': 21, 'Elderly (65+)': 18, 'Not reported': 3, 'Paediatric (<18)': 3} |
| Hypotension | {'Elderly (65+)': 33, 'Adult (18-64)': 7, 'Not reported': 4} |
| Drug interaction | {'Adult (18-64)': 11, 'Elderly (65+)': 29, 'Not reported': 2} |
| Dyspnoea | {'Adult (18-64)': 8, 'Elderly (65+)': 25, 'Not reported': 4} |
| Bradycardia | {'Adult (18-64)': 9, 'Elderly (65+)': 22, 'Not reported': 4, 'Paediatric (<18)': 1} |
| Dizziness | {'Elderly (65+)': 26, 'Adult (18-64)': 7, 'Not reported': 3} |
| Fatigue | {'Elderly (65+)': 21, 'Not reported': 4, 'Adult (18-64)': 8} |

**By sex**

| Item | Value |
| --- | --- |
| Acute kidney injury | {'Male': 38, 'Female': 31, 'Unknown': 2} |
| Drug ineffective | {'Female': 24, 'Male': 21} |
| Hypotension | {'Male': 20, 'Female': 22, 'Unknown': 2} |
| Drug interaction | {'Male': 21, 'Female': 21} |
| Dyspnoea | {'Female': 14, 'Male': 21, 'Unknown': 2} |
| Bradycardia | {'Male': 14, 'Female': 21, 'Unknown': 1} |
| Dizziness | {'Female': 27, 'Male': 8, 'Unknown': 1} |
| Fatigue | {'Female': 17, 'Male': 16} |

**Terms stratified**: Acute kidney injury, Drug ineffective, Hypotension, Drug interaction, Dyspnoea, Bradycardia, Dizziness, Fatigue

*Counting unit: case-level (distinct cases reporting the term)*

*Note: Restricted to the leading Preferred Terms by distinct case count. Cell counts are small; differences between bands are not tested for significance and should not be read as such.*

### Outcomes

Total: 1[^F069],068.

**Counts**

| Item | Value |
| --- | --- |
| Unknown | 381 |
| Recovered/resolved | 357 |
| Recovering/resolving | 148 |
| Not recovered/not resolved/ongoing | 121 |
| Fatal | 61 |

*Counting unit: reaction-row level*

---

## 5. Serious Cases and 15-Day Alert Reports

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 62/62 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Summary stats

Total rows: 1,068[^F001]; Total cases: 1,024[^F002]; Serious cases: 1,024; Non serious cases: 0[^F003]; Serious percentage: 100[^F004]; Expedited 15[^F118]-day alert cases: 1,023[^F114]; Non expedited cases: 1[^F115]; Reporting period start: 2024-12-27; Reporting period end: 2025-12-26.

*Counting unit: case-level (deduplicated on safetyreportid)*

### Alert cases

Alert case count: 1,023[^F114]; Alert fatal count: 67[^F116]; Alert non fatal count: 956[^F117]; Non alert case count: 1[^F115]; Sample size: 15.

**Sample listing**

| Case id | Country | Age | Sex | Reaction | Outcome | Received |
| --- | --- | --- | --- | --- | --- | --- |
| 24780403 | Italy | 85 | Female | Rectal haemorrhage,Deficiency anaemia | Unknown | 20241227 |
| 24780599 | France | 69 | Female | Coma | Recovered/Resolved | 20241227 |
| 24780680 | France | 85 | Male | Acute kidney injury | Recovered/Resolved | 20241227 |
| 24784771 | United Kingdom | 86 | Female | Muscle spasms | Recovered/Resolved | 20241228 |
| 24784845 | United Kingdom | 35 | Male | Chest pain,Anxiety,Panic attack | Not Recovered/Not Resolved/Ongoing | 20241228 |
| 24784920 | United Kingdom | 60 | Female | Genital burning sensation | Not Recovered/Not Resolved/Ongoing | 20241228 |
| 24784985 | United Kingdom | 78 | Male | Pemphigoid | Unknown | 20241228 |
| 24784989 | United Kingdom | 59 | Male | Drug interaction,Hypersensitivity | Unknown | 20241228 |
| 24787006 | United Kingdom | 59 | Male | Bradycardia,Medication error | Not Recovered/Not Resolved/Ongoing | 20241230 |
| 24787240 | United Kingdom | 45 | Male | Muscle twitching,Muscle spasms | Not Recovered/Not Resolved/Ongoing | 20241230 |
| 24787307 | United Kingdom | 64 | Female | Cardiac arrest | Recovering/Resolving | 20241230 |
| 24787627 | Italy | 88 | Female | Hypoglycaemia,Acidosis | Recovering/Resolving | 20241230 |
| 24791327 | France | 81 | Female | Cardiac failure | Not Recovered/Not Resolved/Ongoing | 20241231 |
| 24791598 | France | 72 | Female | Hepatic cytolysis | Recovering/Resolving | 20241231 |
| 24791831 | United Kingdom | not supplied | Unknown | Cardiogenic shock | Unknown | 20241231 |

*Counting unit: case-level*

*Note: Expedited status taken from fulfillexpeditecriteria. Expectedness is not determinable without the product label and is therefore not asserted.*

---

## 6. Trends and Important Observations

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 145/145 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Monthly trends

Months covered: 13[^F131]; Peak month: 2025-07; Peak count: 109[^F132]; Lowest month: 2024-12; Lowest count: 21[^F133]; Mean cases per month: 78.8.

**By month**

| Item | Value |
| --- | --- |
| 2024-12 | 21 |
| 2025-01 | 75 |
| 2025-02 | 94 |
| 2025-03 | 83 |
| 2025-04 | 78 |
| 2025-05 | 80 |
| 2025-06 | 84 |
| 2025-07 | 109 |
| 2025-08 | 64 |
| 2025-09 | 76 |
| 2025-10 | 102 |
| 2025-11 | 75 |
| 2025-12 | 83 |

*Counting unit: case-level*

*Note: First and last months may be partial; the interval does not align to month bounds. A numerical or statistical pattern in reporting volume does not by itself constitute a safety signal — reporting rates are affected by awareness, publicity and reporting practice, and determination of significance rests with a qualified reviewer.*

### Demographics

**Sex**

| Item | Value |
| --- | --- |
| Male | 493 |
| Female | 503 |
| Unknown | 28 |

**Age groups**

| Item | Value |
| --- | --- |
| Paediatric (<18) | 13 |
| Adult (18-64) | 243 |
| Elderly (65+) | 664 |
| Not reported | 104 |

**Age summary**

| Item | Value |
| --- | --- |
| Reported count | 920 |
| Median | 73 |
| Min | 1 |
| Max | 800 |

**Countries**

| Item | Value |
| --- | --- |
| European union (unspecified) | 328 |
| United kingdom | 278 |
| France | 187 |
| Canada | 56 |
| Italy | 52 |
| Germany | 39 |
| Spain | 26 |
| Poland | 21 |
| Portugal | 9 |
| Belgium | 4 |
| United | 4 |
| United states | 3 |
| Ie | 3 |
| Sweden | 2 |
| Sa | 2 |
| … | 7 further entries not shown |

*Counting unit: case-level*

*Note: Country taken from occurcountry (country of occurrence), not reporter country.*

### Reaction analysis

Total reaction occurrences: 3,690[^F038]; Distinct preferred terms: 1,140[^F039]; Distinct case pt pairs: 3,358[^F040]; Rows without codeable pt: 172.

**By occurrence**

| Item | Value |
| --- | --- |
| Acute kidney injury | 72 |
| Drug ineffective | 51 |
| Hypotension | 46 |
| Drug interaction | 44 |
| Dizziness | 40 |
| Bradycardia | 38 |
| Dyspnoea | 38 |
| Fatigue | 35 |
| Off label use | 33 |
| Diarrhoea | 32 |
| 1 | 32 |
| Fall | 31 |
| Condition aggravated | 30 |
| Medication error | 27 |
| Asthenia | 27 |

**By occurrence serious**

| Item | Value |
| --- | --- |
| Acute kidney injury | 72 |
| Drug ineffective | 51 |
| Hypotension | 46 |
| Drug interaction | 44 |
| Dizziness | 40 |
| Bradycardia | 38 |
| Dyspnoea | 38 |
| Fatigue | 35 |
| Off label use | 33 |
| Diarrhoea | 32 |
| 1 | 32 |
| Fall | 31 |
| Condition aggravated | 30 |
| Medication error | 27 |
| Asthenia | 27 |

**By case**

| Item | Value |
| --- | --- |
| Acute kidney injury | 71 |
| Drug ineffective | 45 |
| Hypotension | 44 |
| Drug interaction | 42 |
| Dyspnoea | 37 |
| Bradycardia | 36 |
| Dizziness | 36 |
| Fatigue | 33 |
| Off label use | 30 |
| Diarrhoea | 29 |
| Fall | 29 |
| Condition aggravated | 27 |
| Medication error | 25 |
| Asthenia | 25 |
| Hypokalaemia | 25 |

**By case serious**

| Item | Value |
| --- | --- |
| Acute kidney injury | 71 |
| Drug ineffective | 45 |
| Hypotension | 44 |
| Drug interaction | 42 |
| Dyspnoea | 37 |
| Bradycardia | 36 |
| Dizziness | 36 |
| Fatigue | 33 |
| Off label use | 30 |
| Diarrhoea | 29 |
| Fall | 29 |
| Condition aggravated | 27 |
| Medication error | 25 |
| Asthenia | 25 |
| Hypokalaemia | 25 |

*Counting unit: both — see by_occurrence (reaction-level) and by_case (case-level)*

*Note: 172[^F041] rows carried no codeable Preferred Term (sentinel values such as 'Unknown') and are excluded from PT rankings but retained in case counts. The source dataset contains no System Organ Class field, so this analysis is presented at MedDRA Preferred Term level only; no SOC grouping has been inferred and SOC-level analysis is unavailable.*

---

## 7. History of Safety-Related Actions

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 1/1 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Safety actions

Actions supplied: no; Action count: 0.

*Note: No history-of-actions data source was supplied for this reporting period. The absence of a data source is not evidence that no actions occurred, and no actions may be inferred or exemplified.*

---

## 8. Data Quality and Limitations

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 17/17 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Data quality

Finding count: 7.

**Findings**

| Code | Severity | Summary | Detail |
| --- | --- | --- | --- |
| SERIOUS_NO_VARIANCE | warning | The `serious` field has a single value across all 1024 cases. | Every case is classified 'serious', giving 1024 serious and 0 non-serious. This report presents the value computed from the data. A reviewer should confirm whether the field is fully populated at source, since a seriousness field with no variance cannot discriminate and any 'serious vs non-serious' comparison derived from it is uninformative. |
| SERIOUS_EXPEDITE_DIVERGENCE | info | 1 case(s) where seriousness and expedited status disagree. | 1 case(s) flagged serious but not meeting expedite criteria; 0 case(s) meeting expedite criteria but not flagged serious. Divergence is expected in spontaneous data — expedited reporting depends on expectedness as well as seriousness — but the counts are reported separately here rather than treated as one population. |
| UNCODEABLE_REACTION_TERMS | warning | 172 of 1068 reaction rows carry no codeable Preferred Term. | These rows hold sentinel values (for example 'Unknown') rather than a MedDRA Preferred Term. They are excluded from PT frequency rankings — counting them would place 'Unknown' at the top of the reaction table — but the underlying cases remain in all case-level counts. |
| MISSING_ONSET_AGE | info | Patient onset age is absent for 104 of 1024 cases (10.2%). | Age bands are computed from patient_patientonsetage. Cases without a reported age are shown as 'Not reported' rather than imputed or dropped. |
| MULTI_REACTION_CASES | info | 1068 rows resolve to 1024 unique cases. | 44 additional row(s) arise from cases reporting more than one reaction. Case-level figures deduplicate on safetyreportid; reaction-level figures do not. Every table in this report states which unit it uses. |
| FIELD_ABSENT_PRIMARYSOURCE_REPORTERCOUNTRY | info | Field `primarysource_reportercountry` (reporter country) is not present in the dataset. | Geographic distribution is reported from country of occurrence only. |
| FIELD_ABSENT_PATIENT_PATIENTAGEGROUP | info | Field `patient_patientagegroup` (coarse age group) is not present in the dataset. | Age bands are derived from the numeric onset age field. |

**Severity counts**

| Item | Value |
| --- | --- |
| Warning | 2 |
| Info | 5 |

*Note: Findings are raised for reviewer adjudication. No value in this dataset has been altered, imputed or corrected by this system.*

---

## 9. Case Index and Line Listing

> **Status** GROUNDED · APPROVED · **Source** offline · **Grounding** PASS — 47/47 numerals resolved

*This section was produced by the deterministic renderer, not a language model. It presents the section's evidence packet without interpretation.*

### Case index

Indexed case count: 1,024[^F160]; Indexed row count: 1,068[^F161]; Sample size: 25.

**Listing fields**: safetyreportid, receivedate, occurcountry, patient_patientonsetage, patient_patientsex, patient_reaction_reactionmeddrapt, serious, patient_reaction_reactionoutcome, primarysource_qualification

**Sample listing**

| Safetyreportid | Receivedate | Occurcountry | Patient patientonsetage | Patient patientsex | Patient reaction reactionmeddrapt | Serious | Patient reaction reactionoutcome | Primarysource qualification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 24780403 | 20241227 | Italy | 85.0 | Female | Rectal haemorrhage,Deficiency anaemia | serious | unknown | pharmacist |
| 24780599 | 20241227 | France | 69.0 | Female | Coma | serious | recovered/resolved | physician |
| 24780680 | 20241227 | France | 85.0 | Male | Acute kidney injury | serious | recovered/resolved | physician |
| 24784771 | 20241228 | United Kingdom | 86.0 | Female | Muscle spasms | serious | recovered/resolved | pharmacist |
| 24784845 | 20241228 | United Kingdom | 35.0 | Male | Chest pain,Anxiety,Panic attack | serious | not recovered/not resolved/ongoing | consumer or non-health professional |
| 24784920 | 20241228 | United Kingdom | 60.0 | Female | Genital burning sensation | serious | not recovered/not resolved/ongoing | consumer or non-health professional |
| 24784985 | 20241228 | United Kingdom | 78.0 | Male | Pemphigoid | serious | unknown | pharmacist |
| 24784989 | 20241228 | United Kingdom | 59.0 | Male | Drug interaction,Hypersensitivity | serious | unknown | consumer or non-health professional |
| 24787006 | 20241230 | United Kingdom | 59.0 | Male | Bradycardia,Medication error | serious | not recovered/not resolved/ongoing | consumer or non-health professional |
| 24787240 | 20241230 | United Kingdom | 45.0 | Male | Muscle twitching,Muscle spasms | serious | not recovered/not resolved/ongoing | consumer or non-health professional |
| 24787307 | 20241230 | United Kingdom | 64.0 | Female | Cardiac arrest | serious | recovering/resolving | physician |
| 24787627 | 20241230 | Italy | 88.0 | Female | Hypoglycaemia,Acidosis | serious | recovering/resolving | pharmacist |
| 24791327 | 20241231 | France | 81.0 | Female | Cardiac failure | serious | not recovered/not resolved/ongoing | physician |
| 24791598 | 20241231 | France | 72.0 | Female | Hepatic cytolysis | serious | recovering/resolving | physician |
| 24791831 | 20241231 | United Kingdom | not supplied | Unknown | Cardiogenic shock | serious | unknown | other health professional |

*Counting unit: case-level*

*Note: Full listing is the source dataset; every aggregate traces to safetyreportid.*

---

## Appendix A — Evidence Trace

Every figure marked in the report above carries a fact identifier. Each identifier resolves to the analysis output that produced it, so any statement can be checked against the computed evidence, and from there against the source line listing by safety report identifier.

| Fact | Value | Evidence path | Derivation | Cited in |
| --- | --- | --- | --- | --- |
| F001 | 1,068 | `summary_stats.total_rows` | exact | reporting_period, narrative_summary, summary_analysis, serious_alert_cases |
| F002 | 1,024 | `summary_stats.total_cases`<br>`summary_stats.serious_cases` | exact | reporting_period, serious_alert_cases |
| F003 | 0 | `summary_stats.non_serious_cases` | exact | reporting_period, narrative_summary, summary_analysis, serious_alert_cases |
| F004 | 100 | `summary_stats.serious_percentage` | exact | reporting_period, narrative_summary, summary_analysis, serious_alert_cases |
| F005 | 1,023 | `summary_stats.expedited_15day_alert_cases` | exact | reporting_period, narrative_summary, summary_analysis |
| F006 | 1 | `summary_stats.non_expedited_cases` | exact | reporting_period |
| F007 | 1,024 | `summary_stats.total_cases`<br>`summary_stats.serious_cases`<br>`demographics.sex#sum`<br>`demographics.age_groups#sum`<br>`demographics.countries#sum` | exact | narrative_summary |
| F008 | 1 | `summary_stats.non_expedited_cases`<br>`demographics.age_summary.min`<br>`demographics.countries.Fi`<br>`demographics.countries.Australia`<br>`demographics.countries.Indonesia`<br>`demographics.countries.China`<br>`reaction_analysis.by_occurrence.1#key`<br>`reaction_analysis.by_occurrence_serious.1#key` | exact | narrative_summary |
| F009 | 27 | `summary_stats.reporting_period_start#day`<br>`reaction_analysis.by_occurrence.Medication error`<br>`reaction_analysis.by_occurrence.Asthenia`<br>`reaction_analysis.by_occurrence_serious.Medication error`<br>`reaction_analysis.by_occurrence_serious.Asthenia`<br>`reaction_analysis.by_case.Condition aggravated`<br>`reaction_analysis.by_case_serious.Condition aggravated` | exact | narrative_summary |
| F010 | 26 | `summary_stats.reporting_period_end#day`<br>`demographics.countries.Spain` | exact | narrative_summary, summary_analysis |
| F011 | 67 | `seriousness_breakdown.criteria.Death` | exact | narrative_summary, summary_analysis |
| F012 | 105 | `seriousness_breakdown.criteria.Life-threatening` | exact | narrative_summary, summary_analysis |
| F013 | 480 | `seriousness_breakdown.criteria.Hospitalisation` | exact | narrative_summary, summary_analysis |
| F014 | 43 | `seriousness_breakdown.criteria.Disabling` | exact | narrative_summary, summary_analysis |
| F015 | 7 | `seriousness_breakdown.criteria.Congenital anomaly` | exact | narrative_summary, summary_analysis |
| F016 | 905 | `seriousness_breakdown.criteria.Other medically important` | exact | narrative_summary, summary_analysis |
| F017 | 493 | `demographics.sex.Male` | exact | narrative_summary, trends_observations |
| F018 | 503 | `demographics.sex.Female` | exact | narrative_summary, summary_analysis, trends_observations |
| F019 | 28 | `demographics.sex.Unknown` | exact | narrative_summary, summary_analysis, trends_observations |
| F020 | 13 | `demographics.age_groups.Paediatric (<18)` | exact | narrative_summary, summary_analysis |
| F021 | 243 | `demographics.age_groups.Adult (18-64)` | exact | narrative_summary, summary_analysis, trends_observations |
| F022 | 664 | `demographics.age_groups.Elderly (65+)` | exact | narrative_summary, summary_analysis, trends_observations |
| F023 | 104 | `demographics.age_groups.Not reported` | exact | narrative_summary, summary_analysis, trends_observations |
| F024 | 920 | `demographics.age_summary.reported_count` | exact | narrative_summary, summary_analysis, trends_observations |
| F025 | 73 | `demographics.age_summary.median` | exact | narrative_summary, summary_analysis, trends_observations |
| F026 | 800 | `demographics.age_summary.max` | exact | narrative_summary, summary_analysis, trends_observations |
| F027 | 328 | `demographics.countries.European Union (unspecified)` | exact | narrative_summary, summary_analysis, trends_observations |
| F028 | 278 | `demographics.countries.United Kingdom` | exact | narrative_summary, summary_analysis, trends_observations |
| F029 | 187 | `demographics.countries.France` | exact | narrative_summary, summary_analysis, trends_observations |
| F030 | 56 | `demographics.countries.Canada` | exact | narrative_summary, summary_analysis, trends_observations |
| F031 | 52 | `demographics.countries.Italy` | exact | narrative_summary, summary_analysis, trends_observations |
| F032 | 39 | `demographics.countries.Germany` | exact | narrative_summary, summary_analysis, trends_observations |
| F033 | 21 | `demographics.countries.Poland` | exact | narrative_summary, summary_analysis |
| F034 | 9 | `demographics.countries.Portugal` | exact | narrative_summary, summary_analysis |
| F035 | 4 | `demographics.countries.Belgium`<br>`demographics.countries.United` | exact | narrative_summary, summary_analysis |
| F036 | 3 | `demographics.countries.United States`<br>`demographics.countries.Ie` | exact | narrative_summary, summary_analysis |
| F037 | 2 | `demographics.countries.Sweden`<br>`demographics.countries.Sa`<br>`demographics.countries.Hr`<br>`demographics.countries.Ua`<br>`demographics.countries.Ro` | exact | narrative_summary, summary_analysis |
| F038 | 3,690 | `reaction_analysis.total_reaction_occurrences` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F039 | 1,140 | `reaction_analysis.distinct_preferred_terms` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F040 | 3,358 | `reaction_analysis.distinct_case_pt_pairs` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F041 | 172 | `reaction_analysis.rows_without_codeable_pt` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F042 | 72 | `reaction_analysis.by_occurrence.Acute kidney injury`<br>`reaction_analysis.by_occurrence_serious.Acute kidney injury` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F043 | 51 | `reaction_analysis.by_occurrence.Drug ineffective`<br>`reaction_analysis.by_occurrence_serious.Drug ineffective` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F044 | 46 | `reaction_analysis.by_occurrence.Hypotension`<br>`reaction_analysis.by_occurrence_serious.Hypotension` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F045 | 44 | `reaction_analysis.by_occurrence.Drug interaction`<br>`reaction_analysis.by_occurrence_serious.Drug interaction`<br>`reaction_analysis.by_case.Hypotension`<br>`reaction_analysis.by_case_serious.Hypotension` | exact | narrative_summary, trends_observations |
| F046 | 40 | `reaction_analysis.by_occurrence.Dizziness`<br>`reaction_analysis.by_occurrence_serious.Dizziness` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F047 | 38 | `reaction_analysis.by_occurrence.Bradycardia`<br>`reaction_analysis.by_occurrence.Dyspnoea`<br>`reaction_analysis.by_occurrence_serious.Bradycardia`<br>`reaction_analysis.by_occurrence_serious.Dyspnoea` | exact | narrative_summary, trends_observations |
| F048 | 35 | `reaction_analysis.by_occurrence.Fatigue`<br>`reaction_analysis.by_occurrence_serious.Fatigue` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F049 | 33 | `reaction_analysis.by_occurrence.Off label use`<br>`reaction_analysis.by_occurrence_serious.Off label use`<br>`reaction_analysis.by_case.Fatigue`<br>`reaction_analysis.by_case_serious.Fatigue` | exact | narrative_summary, trends_observations |
| F050 | 32 | `reaction_analysis.by_occurrence.Diarrhoea`<br>`reaction_analysis.by_occurrence.1`<br>`reaction_analysis.by_occurrence_serious.Diarrhoea`<br>`reaction_analysis.by_occurrence_serious.1` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F051 | 31 | `reaction_analysis.by_occurrence.Fall`<br>`reaction_analysis.by_occurrence_serious.Fall` | exact | narrative_summary, trends_observations |
| F052 | 30 | `reaction_analysis.by_occurrence.Condition aggravated`<br>`reaction_analysis.by_occurrence_serious.Condition aggravated`<br>`reaction_analysis.by_case.Off label use`<br>`reaction_analysis.by_case_serious.Off label use` | exact | narrative_summary, adverse_event_analysis, trends_observations |
| F053 | 71 | `reaction_analysis.by_case.Acute kidney injury`<br>`reaction_analysis.by_case_serious.Acute kidney injury` | exact | narrative_summary, trends_observations |
| F054 | 45 | `reaction_analysis.by_case.Drug ineffective`<br>`reaction_analysis.by_case_serious.Drug ineffective` | exact | narrative_summary, trends_observations |
| F055 | 42 | `reaction_analysis.by_case.Drug interaction`<br>`reaction_analysis.by_case_serious.Drug interaction` | exact | narrative_summary, trends_observations |
| F056 | 37 | `reaction_analysis.by_case.Dyspnoea`<br>`reaction_analysis.by_case_serious.Dyspnoea` | exact | narrative_summary, trends_observations |
| F057 | 36 | `reaction_analysis.by_case.Bradycardia`<br>`reaction_analysis.by_case.Dizziness`<br>`reaction_analysis.by_case_serious.Bradycardia`<br>`reaction_analysis.by_case_serious.Dizziness` | exact | narrative_summary, trends_observations |
| F058 | 29 | `reaction_analysis.by_case.Diarrhoea`<br>`reaction_analysis.by_case.Fall`<br>`reaction_analysis.by_case_serious.Diarrhoea`<br>`reaction_analysis.by_case_serious.Fall` | exact | narrative_summary, trends_observations |
| F059 | 25 | `reaction_analysis.by_case.Medication error`<br>`reaction_analysis.by_case.Asthenia`<br>`reaction_analysis.by_case.Hypokalaemia`<br>`reaction_analysis.by_case_serious.Medication error`<br>`reaction_analysis.by_case_serious.Asthenia`<br>`reaction_analysis.by_case_serious.Hypokalaemia` | exact | narrative_summary, trends_observations |
| F060 | 1,024 | `summary_stats.total_cases`<br>`summary_stats.serious_cases`<br>`demographics.sex#sum`<br>`demographics.age_groups#sum`<br>`demographics.countries#sum`<br>`reporters.counts#sum` | exact | summary_analysis |
| F061 | 1 | `summary_stats.non_expedited_cases`<br>`demographics.age_summary.min`<br>`demographics.countries.Fi`<br>`demographics.countries.Australia`<br>`demographics.countries.Indonesia`<br>`demographics.countries.China` | exact | summary_analysis |
| F062 | 493 | `demographics.sex.Male`<br>`reporters.counts.Physician` | exact | summary_analysis |
| F063 | 255 | `reporters.counts.Pharmacist` | exact | summary_analysis |
| F064 | 161 | `reporters.counts.Other Health Professional` | exact | summary_analysis |
| F065 | 115 | `reporters.counts.Consumer Or Non-Health Professional` | exact | summary_analysis |
| F066 | 44 | `reaction_analysis.by_occurrence.Drug interaction`<br>`reaction_analysis.by_occurrence_serious.Drug interaction`<br>`reaction_analysis.by_case.Hypotension`<br>`reaction_analysis.by_case_serious.Hypotension`<br>`reaction_stratification.by_age_band.Hypotension#sum`<br>`reaction_stratification.by_sex.Hypotension#sum` | exact | adverse_event_analysis |
| F067 | 38 | `reaction_analysis.by_occurrence.Bradycardia`<br>`reaction_analysis.by_occurrence.Dyspnoea`<br>`reaction_analysis.by_occurrence_serious.Bradycardia`<br>`reaction_analysis.by_occurrence_serious.Dyspnoea`<br>`reaction_stratification.by_sex.Acute kidney injury.Male` | exact | adverse_event_analysis |
| F068 | 33 | `reaction_analysis.by_occurrence.Off label use`<br>`reaction_analysis.by_occurrence_serious.Off label use`<br>`reaction_analysis.by_case.Fatigue`<br>`reaction_analysis.by_case_serious.Fatigue`<br>`reaction_stratification.by_age_band.Hypotension.Elderly (65+)`<br>`reaction_stratification.by_age_band.Fatigue#sum`<br>`reaction_stratification.by_sex.Fatigue#sum` | exact | adverse_event_analysis |
| F069 | 1 | `reaction_analysis.by_occurrence.1#key`<br>`reaction_analysis.by_occurrence_serious.1#key`<br>`reaction_stratification.by_age_band.Bradycardia.Paediatric (<18)`<br>`reaction_stratification.by_sex.Bradycardia.Unknown`<br>`reaction_stratification.by_sex.Dizziness.Unknown`<br>`reaction_stratification.terms_stratified[1]#key#embedded` | exact | adverse_event_analysis |
| F070 | 31 | `reaction_analysis.by_occurrence.Fall`<br>`reaction_analysis.by_occurrence_serious.Fall`<br>`reaction_stratification.by_sex.Acute kidney injury.Female` | exact | adverse_event_analysis |
| F071 | 27 | `reaction_analysis.by_occurrence.Medication error`<br>`reaction_analysis.by_occurrence.Asthenia`<br>`reaction_analysis.by_occurrence_serious.Medication error`<br>`reaction_analysis.by_occurrence_serious.Asthenia`<br>`reaction_analysis.by_case.Condition aggravated`<br>`reaction_analysis.by_case_serious.Condition aggravated`<br>`reaction_stratification.by_sex.Dizziness.Female` | exact | adverse_event_analysis |
| F072 | 71 | `reaction_analysis.by_case.Acute kidney injury`<br>`reaction_analysis.by_case_serious.Acute kidney injury`<br>`reaction_stratification.by_age_band.Acute kidney injury#sum`<br>`reaction_stratification.by_sex.Acute kidney injury#sum` | exact | adverse_event_analysis |
| F073 | 45 | `reaction_analysis.by_case.Drug ineffective`<br>`reaction_analysis.by_case_serious.Drug ineffective`<br>`reaction_stratification.by_age_band.Drug ineffective#sum`<br>`reaction_stratification.by_sex.Drug ineffective#sum` | exact | adverse_event_analysis |
| F074 | 42 | `reaction_analysis.by_case.Drug interaction`<br>`reaction_analysis.by_case_serious.Drug interaction`<br>`reaction_stratification.by_age_band.Drug interaction#sum`<br>`reaction_stratification.by_sex.Drug interaction#sum` | exact | adverse_event_analysis |
| F075 | 37 | `reaction_analysis.by_case.Dyspnoea`<br>`reaction_analysis.by_case_serious.Dyspnoea`<br>`reaction_stratification.by_age_band.Dyspnoea#sum`<br>`reaction_stratification.by_sex.Dyspnoea#sum` | exact | adverse_event_analysis |
| F076 | 36 | `reaction_analysis.by_case.Bradycardia`<br>`reaction_analysis.by_case.Dizziness`<br>`reaction_analysis.by_case_serious.Bradycardia`<br>`reaction_analysis.by_case_serious.Dizziness`<br>`reaction_stratification.by_age_band.Bradycardia#sum`<br>`reaction_stratification.by_age_band.Dizziness#sum`<br>`reaction_stratification.by_sex.Bradycardia#sum`<br>`reaction_stratification.by_sex.Dizziness#sum` | exact | adverse_event_analysis |
| F077 | 29 | `reaction_analysis.by_case.Diarrhoea`<br>`reaction_analysis.by_case.Fall`<br>`reaction_analysis.by_case_serious.Diarrhoea`<br>`reaction_analysis.by_case_serious.Fall`<br>`reaction_stratification.by_age_band.Drug interaction.Elderly (65+)` | exact | adverse_event_analysis |
| F078 | 25 | `reaction_analysis.by_case.Medication error`<br>`reaction_analysis.by_case.Asthenia`<br>`reaction_analysis.by_case.Hypokalaemia`<br>`reaction_analysis.by_case_serious.Medication error`<br>`reaction_analysis.by_case_serious.Asthenia`<br>`reaction_analysis.by_case_serious.Hypokalaemia`<br>`reaction_stratification.by_age_band.Dyspnoea.Elderly (65+)` | exact | adverse_event_analysis |
| F079 | 53, | `reaction_stratification.by_age_band.Acute kidney injury.Elderly (65+)` | exact | adverse_event_analysis |
| F080 | 18 | `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Drug ineffective.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Drug ineffective.Elderly (65+)`<br>`reaction_stratification.by_age_band.Drug ineffective.Paediatric (<18)#key#embedded`<br>`reaction_stratification.by_age_band.Hypotension.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Drug interaction.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Dyspnoea.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Bradycardia.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Bradycardia.Paediatric (<18)#key#embedded`<br>`reaction_stratification.by_age_band.Dizziness.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Fatigue.Adult (18-64)#key#embedded` | exact | adverse_event_analysis |
| F081 | 16, | `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)`<br>`reaction_stratification.by_sex.Fatigue.Male` | exact | adverse_event_analysis |
| F082 | 2 | `reaction_stratification.by_age_band.Acute kidney injury.Not reported`<br>`reaction_stratification.by_age_band.Drug interaction.Not reported`<br>`reaction_stratification.by_sex.Acute kidney injury.Unknown`<br>`reaction_stratification.by_sex.Hypotension.Unknown`<br>`reaction_stratification.by_sex.Dyspnoea.Unknown`<br>`reaction_stratification.terms_stratified[2]#key#embedded` | exact | adverse_event_analysis |
| F083 | 21, | `reaction_stratification.by_age_band.Drug ineffective.Adult (18-64)`<br>`reaction_stratification.by_age_band.Fatigue.Elderly (65+)`<br>`reaction_stratification.by_sex.Drug ineffective.Male`<br>`reaction_stratification.by_sex.Drug interaction.Male`<br>`reaction_stratification.by_sex.Drug interaction.Female`<br>`reaction_stratification.by_sex.Dyspnoea.Male`<br>`reaction_stratification.by_sex.Bradycardia.Female` | exact | adverse_event_analysis |
| F084 | 18, | `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Drug ineffective.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Drug ineffective.Elderly (65+)`<br>`reaction_stratification.by_age_band.Drug ineffective.Paediatric (<18)#key#embedded`<br>`reaction_stratification.by_age_band.Hypotension.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Drug interaction.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Dyspnoea.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Bradycardia.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Bradycardia.Paediatric (<18)#key#embedded`<br>`reaction_stratification.by_age_band.Dizziness.Adult (18-64)#key#embedded`<br>`reaction_stratification.by_age_band.Fatigue.Adult (18-64)#key#embedded` | exact | adverse_event_analysis |
| F085 | 3, | `reaction_stratification.by_age_band.Drug ineffective.Not reported`<br>`reaction_stratification.by_age_band.Drug ineffective.Paediatric (<18)`<br>`reaction_stratification.by_age_band.Dizziness.Not reported`<br>`reaction_stratification.terms_stratified[3]#key#embedded` | exact | adverse_event_analysis |
| F086 | 3 | `reaction_stratification.by_age_band.Drug ineffective.Not reported`<br>`reaction_stratification.by_age_band.Drug ineffective.Paediatric (<18)`<br>`reaction_stratification.by_age_band.Dizziness.Not reported`<br>`reaction_stratification.terms_stratified[3]#key#embedded` | exact | adverse_event_analysis |
| F087 | 33, | `reaction_analysis.by_occurrence.Off label use`<br>`reaction_analysis.by_occurrence_serious.Off label use`<br>`reaction_analysis.by_case.Fatigue`<br>`reaction_analysis.by_case_serious.Fatigue`<br>`reaction_stratification.by_age_band.Hypotension.Elderly (65+)`<br>`reaction_stratification.by_age_band.Fatigue#sum`<br>`reaction_stratification.by_sex.Fatigue#sum` | exact | adverse_event_analysis |
| F088 | 7, | `reaction_stratification.by_age_band.Hypotension.Adult (18-64)`<br>`reaction_stratification.by_age_band.Dizziness.Adult (18-64)`<br>`reaction_stratification.terms_stratified[7]#key#embedded` | exact | adverse_event_analysis |
| F089 | 4 | `reaction_stratification.by_age_band.Hypotension.Not reported`<br>`reaction_stratification.by_age_band.Dyspnoea.Not reported`<br>`reaction_stratification.by_age_band.Bradycardia.Not reported`<br>`reaction_stratification.by_age_band.Fatigue.Not reported`<br>`reaction_stratification.terms_stratified[4]#key#embedded` | exact | adverse_event_analysis |
| F090 | 11, | `reaction_stratification.by_age_band.Drug interaction.Adult (18-64)` | exact | adverse_event_analysis |
| F091 | 29, | `reaction_analysis.by_case.Diarrhoea`<br>`reaction_analysis.by_case.Fall`<br>`reaction_analysis.by_case_serious.Diarrhoea`<br>`reaction_analysis.by_case_serious.Fall`<br>`reaction_stratification.by_age_band.Drug interaction.Elderly (65+)` | exact | adverse_event_analysis |
| F092 | 8, | `reaction_stratification.by_age_band.Dyspnoea.Adult (18-64)`<br>`reaction_stratification.by_age_band.Fatigue.Adult (18-64)`<br>`reaction_stratification.by_sex.Dizziness.Male` | exact | adverse_event_analysis |
| F093 | 25, | `reaction_analysis.by_case.Medication error`<br>`reaction_analysis.by_case.Asthenia`<br>`reaction_analysis.by_case.Hypokalaemia`<br>`reaction_analysis.by_case_serious.Medication error`<br>`reaction_analysis.by_case_serious.Asthenia`<br>`reaction_analysis.by_case_serious.Hypokalaemia`<br>`reaction_stratification.by_age_band.Dyspnoea.Elderly (65+)` | exact | adverse_event_analysis |
| F094 | 9, | `reaction_stratification.by_age_band.Bradycardia.Adult (18-64)` | exact | adverse_event_analysis |
| F095 | 22, | `reaction_stratification.by_age_band.Bradycardia.Elderly (65+)`<br>`reaction_stratification.by_sex.Hypotension.Female` | exact | adverse_event_analysis |
| F096 | 4, | `reaction_stratification.by_age_band.Hypotension.Not reported`<br>`reaction_stratification.by_age_band.Dyspnoea.Not reported`<br>`reaction_stratification.by_age_band.Bradycardia.Not reported`<br>`reaction_stratification.by_age_band.Fatigue.Not reported`<br>`reaction_stratification.terms_stratified[4]#key#embedded` | exact | adverse_event_analysis |
| F097 | 26, | `reaction_stratification.by_age_band.Dizziness.Elderly (65+)` | exact | adverse_event_analysis |
| F098 | 8 | `reaction_stratification.by_age_band.Dyspnoea.Adult (18-64)`<br>`reaction_stratification.by_age_band.Fatigue.Adult (18-64)`<br>`reaction_stratification.by_sex.Dizziness.Male` | exact | adverse_event_analysis |
| F099 | 38, | `reaction_analysis.by_occurrence.Bradycardia`<br>`reaction_analysis.by_occurrence.Dyspnoea`<br>`reaction_analysis.by_occurrence_serious.Bradycardia`<br>`reaction_analysis.by_occurrence_serious.Dyspnoea`<br>`reaction_stratification.by_sex.Acute kidney injury.Male` | exact | adverse_event_analysis |
| F100 | 31, | `reaction_analysis.by_occurrence.Fall`<br>`reaction_analysis.by_occurrence_serious.Fall`<br>`reaction_stratification.by_sex.Acute kidney injury.Female` | exact | adverse_event_analysis |
| F101 | 24, | `reaction_stratification.by_sex.Drug ineffective.Female` | exact | adverse_event_analysis |
| F102 | 21 | `reaction_stratification.by_age_band.Drug ineffective.Adult (18-64)`<br>`reaction_stratification.by_age_band.Fatigue.Elderly (65+)`<br>`reaction_stratification.by_sex.Drug ineffective.Male`<br>`reaction_stratification.by_sex.Drug interaction.Male`<br>`reaction_stratification.by_sex.Drug interaction.Female`<br>`reaction_stratification.by_sex.Dyspnoea.Male`<br>`reaction_stratification.by_sex.Bradycardia.Female` | exact | adverse_event_analysis |
| F103 | 20, | `reaction_stratification.by_sex.Hypotension.Male` | exact | adverse_event_analysis |
| F104 | 14, | `reaction_stratification.by_sex.Dyspnoea.Female`<br>`reaction_stratification.by_sex.Bradycardia.Male` | exact | adverse_event_analysis |
| F105 | 27, | `reaction_analysis.by_occurrence.Medication error`<br>`reaction_analysis.by_occurrence.Asthenia`<br>`reaction_analysis.by_occurrence_serious.Medication error`<br>`reaction_analysis.by_occurrence_serious.Asthenia`<br>`reaction_analysis.by_case.Condition aggravated`<br>`reaction_analysis.by_case_serious.Condition aggravated`<br>`reaction_stratification.by_sex.Dizziness.Female` | exact | adverse_event_analysis |
| F106 | 17, | `reaction_stratification.by_sex.Fatigue.Female` | exact | adverse_event_analysis |
| F107 | 16 | `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)`<br>`reaction_stratification.by_sex.Fatigue.Male` | exact | adverse_event_analysis |
| F108 | 1,068 | `outcomes.total`<br>`outcomes.counts#sum` | exact | adverse_event_analysis |
| F109 | 381 | `outcomes.counts.unknown` | exact | adverse_event_analysis |
| F110 | 357 | `outcomes.counts.recovered/resolved` | exact | adverse_event_analysis |
| F111 | 148 | `outcomes.counts.recovering/resolving` | exact | adverse_event_analysis |
| F112 | 121 | `outcomes.counts.not recovered/not resolved/ongoing` | exact | adverse_event_analysis |
| F113 | 61 | `outcomes.counts.fatal` | exact | adverse_event_analysis |
| F114 | 1,023 | `summary_stats.expedited_15day_alert_cases`<br>`alert_cases.alert_case_count` | exact | serious_alert_cases |
| F115 | 1 | `summary_stats.non_expedited_cases`<br>`alert_cases.non_alert_case_count` | exact | serious_alert_cases |
| F116 | 67 | `alert_cases.alert_fatal_count` | exact | serious_alert_cases |
| F117 | 956 | `alert_cases.alert_non_fatal_count` | exact | serious_alert_cases |
| F118 | 15 | `summary_stats.expedited_15day_alert_cases#key#embedded`<br>`alert_cases.sample_listing[13].case_id#month`<br>`alert_cases.sample_size` | exact | serious_alert_cases |
| F119 | 85 | `alert_cases.sample_listing[0].age`<br>`alert_cases.sample_listing[2].age`<br>`alert_cases.sample_listing[6].case_id#day` | exact | serious_alert_cases |
| F120 | 69 | `alert_cases.sample_listing[1].age` | exact | serious_alert_cases |
| F121 | 86 | `alert_cases.sample_listing[3].age` | exact | serious_alert_cases |
| F122 | 35 | `alert_cases.sample_listing[4].age` | exact | serious_alert_cases |
| F123 | 60 | `alert_cases.sample_listing[5].age` | exact | serious_alert_cases |
| F124 | 78 | `alert_cases.sample_listing[6].age` | exact | serious_alert_cases |
| F125 | 59 | `alert_cases.sample_listing[7].age`<br>`alert_cases.sample_listing[8].age` | exact | serious_alert_cases |
| F126 | 45 | `alert_cases.sample_listing[4].case_id#day`<br>`alert_cases.sample_listing[9].age` | exact | serious_alert_cases |
| F127 | 64 | `alert_cases.sample_listing[10].age` | exact | serious_alert_cases |
| F128 | 88 | `alert_cases.sample_listing[11].age` | exact | serious_alert_cases |
| F129 | 81 | `alert_cases.sample_listing[12].age` | exact | serious_alert_cases |
| F130 | 72 | `alert_cases.sample_listing[9].case_id#month`<br>`alert_cases.sample_listing[13].age` | exact | serious_alert_cases |
| F131 | 13 | `monthly_trends.months_covered`<br>`demographics.age_groups.Paediatric (<18)` | exact | trends_observations |
| F132 | 109 | `monthly_trends.by_month.2025-07`<br>`monthly_trends.peak_count` | exact | trends_observations |
| F133 | 21 | `monthly_trends.by_month.2024-12`<br>`monthly_trends.lowest_count`<br>`demographics.countries.Poland` | exact | trends_observations |
| F134 | 78.8 | `monthly_trends.mean_cases_per_month` | exact | trends_observations |
| F135 | 01 | `monthly_trends.by_month.2025-01#key#month`<br>`demographics.age_summary.min`<br>`demographics.countries.Fi`<br>`demographics.countries.Australia`<br>`demographics.countries.Indonesia`<br>`demographics.countries.China`<br>`reaction_analysis.by_occurrence.1#key`<br>`reaction_analysis.by_occurrence_serious.1#key` | exact | trends_observations |
| F136 | 75 | `monthly_trends.by_month.2025-01`<br>`monthly_trends.by_month.2025-11` | exact | trends_observations |
| F137 | 02 | `monthly_trends.by_month.2025-02#key#month`<br>`demographics.countries.Sweden`<br>`demographics.countries.Sa`<br>`demographics.countries.Hr`<br>`demographics.countries.Ua`<br>`demographics.countries.Ro` | exact | trends_observations |
| F138 | 94 | `monthly_trends.by_month.2025-02` | exact | trends_observations |
| F139 | 03 | `monthly_trends.by_month.2025-03#key#month`<br>`demographics.countries.United States`<br>`demographics.countries.Ie` | exact | trends_observations |
| F140 | 83 | `monthly_trends.by_month.2025-03`<br>`monthly_trends.by_month.2025-12` | exact | trends_observations |
| F141 | 04 | `monthly_trends.by_month.2025-04#key#month`<br>`demographics.countries.Belgium`<br>`demographics.countries.United` | exact | trends_observations |
| F142 | 78 | `monthly_trends.by_month.2025-04` | exact | trends_observations |
| F143 | 80 | `monthly_trends.by_month.2025-05` | exact | trends_observations |
| F144 | 84 | `monthly_trends.by_month.2025-06` | exact | trends_observations |
| F145 | 64 | `monthly_trends.by_month.2025-08`<br>`demographics.age_groups.Adult (18-64)#key#embedded` | exact | trends_observations |
| F146 | 09 | `monthly_trends.by_month.2025-09#key#month`<br>`demographics.countries.Portugal` | exact | trends_observations |
| F147 | 76 | `monthly_trends.by_month.2025-09` | exact | trends_observations |
| F148 | 102 | `monthly_trends.by_month.2025-10` | exact | trends_observations |
| F149 | 1 | `monthly_trends.by_month.2025-01#key#month`<br>`demographics.age_summary.min`<br>`demographics.countries.Fi`<br>`demographics.countries.Australia`<br>`demographics.countries.Indonesia`<br>`demographics.countries.China`<br>`reaction_analysis.by_occurrence.1#key`<br>`reaction_analysis.by_occurrence_serious.1#key` | exact | trends_observations |
| F150 | 26 | `demographics.countries.Spain` | exact | trends_observations |
| F151 | 9 | `monthly_trends.by_month.2025-09#key#month`<br>`demographics.countries.Portugal` | exact | trends_observations |
| F152 | 4 | `monthly_trends.by_month.2025-04#key#month`<br>`demographics.countries.Belgium`<br>`demographics.countries.United` | exact | trends_observations |
| F153 | 3 | `monthly_trends.by_month.2025-03#key#month`<br>`demographics.countries.United States`<br>`demographics.countries.Ie` | exact | trends_observations |
| F154 | 2 | `monthly_trends.by_month.2025-02#key#month`<br>`demographics.countries.Sweden`<br>`demographics.countries.Sa`<br>`demographics.countries.Hr`<br>`demographics.countries.Ua`<br>`demographics.countries.Ro` | exact | trends_observations |
| F155 | 27 | `reaction_analysis.by_occurrence.Medication error`<br>`reaction_analysis.by_occurrence.Asthenia`<br>`reaction_analysis.by_occurrence_serious.Medication error`<br>`reaction_analysis.by_occurrence_serious.Asthenia`<br>`reaction_analysis.by_case.Condition aggravated`<br>`reaction_analysis.by_case_serious.Condition aggravated` | exact | trends_observations |
| F156 | 0 | `safety_actions.action_count` | exact | history_actions |
| F157 | 7 | `data_quality.finding_count`<br>`data_quality.severity_counts#sum` | exact | data_quality |
| F158 | 2 | `data_quality.severity_counts.warning` | exact | data_quality |
| F159 | 5 | `data_quality.severity_counts.info` | exact | data_quality |
| F160 | 1,024 | `case_index.indexed_case_count` | exact | case_index |
| F161 | 1,068 | `case_index.indexed_row_count` | exact | case_index |
| F162 | 25 | `case_index.sample_listing[21].receivedate#day`<br>`case_index.sample_size` | exact | case_index |
| F163 | 85.0 | `case_index.sample_listing[0].patient_patientonsetage`<br>`case_index.sample_listing[2].patient_patientonsetage`<br>`case_index.sample_listing[6].safetyreportid#day` | exact | case_index |
| F164 | 69.0 | `case_index.sample_listing[1].patient_patientonsetage` | exact | case_index |
| F165 | 86.0 | `case_index.sample_listing[3].patient_patientonsetage`<br>`case_index.sample_listing[24].safetyreportid#month` | exact | case_index |
| F166 | 35.0 | `case_index.sample_listing[4].patient_patientonsetage`<br>`case_index.sample_listing[21].safetyreportid#day` | exact | case_index |
| F167 | 60.0 | `case_index.sample_listing[5].patient_patientonsetage` | exact | case_index |
| F168 | 78.0 | `case_index.sample_listing[6].patient_patientonsetage` | exact | case_index |
| F169 | 59.0 | `case_index.sample_listing[7].patient_patientonsetage`<br>`case_index.sample_listing[8].patient_patientonsetage` | exact | case_index |
| F170 | 45.0 | `case_index.sample_listing[4].safetyreportid#day`<br>`case_index.sample_listing[9].patient_patientonsetage`<br>`case_index.sample_listing[15].safetyreportid#day` | exact | case_index |
| F171 | 64.0 | `case_index.sample_listing[10].patient_patientonsetage` | exact | case_index |
| F172 | 88.0 | `case_index.sample_listing[11].patient_patientonsetage` | exact | case_index |
| F173 | 81.0 | `case_index.sample_listing[12].patient_patientonsetage` | exact | case_index |
| F174 | 72.0 | `case_index.sample_listing[9].safetyreportid#month`<br>`case_index.sample_listing[13].patient_patientonsetage` | exact | case_index |

<!-- footnote definitions -->

[^F001]: `summary_stats.total_rows` — matches summary_stats.total_rows
[^F002]: `summary_stats.total_cases` — matches summary_stats.total_cases (+1 more)
[^F003]: `summary_stats.non_serious_cases` — matches summary_stats.non_serious_cases
[^F004]: `summary_stats.serious_percentage` — matches summary_stats.serious_percentage
[^F005]: `summary_stats.expedited_15day_alert_cases` — matches summary_stats.expedited_15day_alert_cases
[^F006]: `summary_stats.non_expedited_cases` — matches summary_stats.non_expedited_cases
[^F007]: `summary_stats.total_cases` — matches summary_stats.total_cases (+4 more)
[^F008]: `summary_stats.non_expedited_cases` — matches summary_stats.non_expedited_cases (+7 more)
[^F009]: `summary_stats.reporting_period_start#day` — matches summary_stats.reporting_period_start#day (+6 more)
[^F010]: `summary_stats.reporting_period_end#day` — matches summary_stats.reporting_period_end#day (+1 more)
[^F011]: `seriousness_breakdown.criteria.Death` — matches seriousness_breakdown.criteria.Death
[^F012]: `seriousness_breakdown.criteria.Life-threatening` — matches seriousness_breakdown.criteria.Life-threatening
[^F013]: `seriousness_breakdown.criteria.Hospitalisation` — matches seriousness_breakdown.criteria.Hospitalisation
[^F014]: `seriousness_breakdown.criteria.Disabling` — matches seriousness_breakdown.criteria.Disabling
[^F015]: `seriousness_breakdown.criteria.Congenital anomaly` — matches seriousness_breakdown.criteria.Congenital anomaly
[^F016]: `seriousness_breakdown.criteria.Other medically important` — matches seriousness_breakdown.criteria.Other medically important
[^F017]: `demographics.sex.Male` — matches demographics.sex.Male
[^F018]: `demographics.sex.Female` — matches demographics.sex.Female
[^F019]: `demographics.sex.Unknown` — matches demographics.sex.Unknown
[^F020]: `demographics.age_groups.Paediatric (<18)` — matches demographics.age_groups.Paediatric (<18)
[^F021]: `demographics.age_groups.Adult (18-64)` — matches demographics.age_groups.Adult (18-64)
[^F022]: `demographics.age_groups.Elderly (65+)` — matches demographics.age_groups.Elderly (65+)
[^F023]: `demographics.age_groups.Not reported` — matches demographics.age_groups.Not reported
[^F024]: `demographics.age_summary.reported_count` — matches demographics.age_summary.reported_count
[^F025]: `demographics.age_summary.median` — matches demographics.age_summary.median
[^F026]: `demographics.age_summary.max` — matches demographics.age_summary.max
[^F027]: `demographics.countries.European Union (unspecified)` — matches demographics.countries.European Union (unspecified)
[^F028]: `demographics.countries.United Kingdom` — matches demographics.countries.United Kingdom
[^F029]: `demographics.countries.France` — matches demographics.countries.France
[^F030]: `demographics.countries.Canada` — matches demographics.countries.Canada
[^F031]: `demographics.countries.Italy` — matches demographics.countries.Italy
[^F032]: `demographics.countries.Germany` — matches demographics.countries.Germany
[^F033]: `demographics.countries.Poland` — matches demographics.countries.Poland
[^F034]: `demographics.countries.Portugal` — matches demographics.countries.Portugal
[^F035]: `demographics.countries.Belgium` — matches demographics.countries.Belgium (+1 more)
[^F036]: `demographics.countries.United States` — matches demographics.countries.United States (+1 more)
[^F037]: `demographics.countries.Sweden` — matches demographics.countries.Sweden (+4 more)
[^F038]: `reaction_analysis.total_reaction_occurrences` — matches reaction_analysis.total_reaction_occurrences
[^F039]: `reaction_analysis.distinct_preferred_terms` — matches reaction_analysis.distinct_preferred_terms
[^F040]: `reaction_analysis.distinct_case_pt_pairs` — matches reaction_analysis.distinct_case_pt_pairs
[^F041]: `reaction_analysis.rows_without_codeable_pt` — matches reaction_analysis.rows_without_codeable_pt
[^F042]: `reaction_analysis.by_occurrence.Acute kidney injury` — matches reaction_analysis.by_occurrence.Acute kidney injury (+1 more)
[^F043]: `reaction_analysis.by_occurrence.Drug ineffective` — matches reaction_analysis.by_occurrence.Drug ineffective (+1 more)
[^F044]: `reaction_analysis.by_occurrence.Hypotension` — matches reaction_analysis.by_occurrence.Hypotension (+1 more)
[^F045]: `reaction_analysis.by_occurrence.Drug interaction` — matches reaction_analysis.by_occurrence.Drug interaction (+3 more)
[^F046]: `reaction_analysis.by_occurrence.Dizziness` — matches reaction_analysis.by_occurrence.Dizziness (+1 more)
[^F047]: `reaction_analysis.by_occurrence.Bradycardia` — matches reaction_analysis.by_occurrence.Bradycardia (+3 more)
[^F048]: `reaction_analysis.by_occurrence.Fatigue` — matches reaction_analysis.by_occurrence.Fatigue (+1 more)
[^F049]: `reaction_analysis.by_occurrence.Off label use` — matches reaction_analysis.by_occurrence.Off label use (+3 more)
[^F050]: `reaction_analysis.by_occurrence.Diarrhoea` — matches reaction_analysis.by_occurrence.Diarrhoea (+3 more)
[^F051]: `reaction_analysis.by_occurrence.Fall` — matches reaction_analysis.by_occurrence.Fall (+1 more)
[^F052]: `reaction_analysis.by_occurrence.Condition aggravated` — matches reaction_analysis.by_occurrence.Condition aggravated (+3 more)
[^F053]: `reaction_analysis.by_case.Acute kidney injury` — matches reaction_analysis.by_case.Acute kidney injury (+1 more)
[^F054]: `reaction_analysis.by_case.Drug ineffective` — matches reaction_analysis.by_case.Drug ineffective (+1 more)
[^F055]: `reaction_analysis.by_case.Drug interaction` — matches reaction_analysis.by_case.Drug interaction (+1 more)
[^F056]: `reaction_analysis.by_case.Dyspnoea` — matches reaction_analysis.by_case.Dyspnoea (+1 more)
[^F057]: `reaction_analysis.by_case.Bradycardia` — matches reaction_analysis.by_case.Bradycardia (+3 more)
[^F058]: `reaction_analysis.by_case.Diarrhoea` — matches reaction_analysis.by_case.Diarrhoea (+3 more)
[^F059]: `reaction_analysis.by_case.Medication error` — matches reaction_analysis.by_case.Medication error (+5 more)
[^F060]: `summary_stats.total_cases` — matches summary_stats.total_cases (+5 more)
[^F061]: `summary_stats.non_expedited_cases` — matches summary_stats.non_expedited_cases (+5 more)
[^F062]: `demographics.sex.Male` — matches demographics.sex.Male (+1 more)
[^F063]: `reporters.counts.Pharmacist` — matches reporters.counts.Pharmacist
[^F064]: `reporters.counts.Other Health Professional` — matches reporters.counts.Other Health Professional
[^F065]: `reporters.counts.Consumer Or Non-Health Professional` — matches reporters.counts.Consumer Or Non-Health Professional
[^F066]: `reaction_analysis.by_occurrence.Drug interaction` — matches reaction_analysis.by_occurrence.Drug interaction (+5 more)
[^F067]: `reaction_analysis.by_occurrence.Bradycardia` — matches reaction_analysis.by_occurrence.Bradycardia (+4 more)
[^F068]: `reaction_analysis.by_occurrence.Off label use` — matches reaction_analysis.by_occurrence.Off label use (+6 more)
[^F069]: `reaction_analysis.by_occurrence.1#key` — matches reaction_analysis.by_occurrence.1#key (+5 more)
[^F070]: `reaction_analysis.by_occurrence.Fall` — matches reaction_analysis.by_occurrence.Fall (+2 more)
[^F071]: `reaction_analysis.by_occurrence.Medication error` — matches reaction_analysis.by_occurrence.Medication error (+6 more)
[^F072]: `reaction_analysis.by_case.Acute kidney injury` — matches reaction_analysis.by_case.Acute kidney injury (+3 more)
[^F073]: `reaction_analysis.by_case.Drug ineffective` — matches reaction_analysis.by_case.Drug ineffective (+3 more)
[^F074]: `reaction_analysis.by_case.Drug interaction` — matches reaction_analysis.by_case.Drug interaction (+3 more)
[^F075]: `reaction_analysis.by_case.Dyspnoea` — matches reaction_analysis.by_case.Dyspnoea (+3 more)
[^F076]: `reaction_analysis.by_case.Bradycardia` — matches reaction_analysis.by_case.Bradycardia (+7 more)
[^F077]: `reaction_analysis.by_case.Diarrhoea` — matches reaction_analysis.by_case.Diarrhoea (+4 more)
[^F078]: `reaction_analysis.by_case.Medication error` — matches reaction_analysis.by_case.Medication error (+6 more)
[^F079]: `reaction_stratification.by_age_band.Acute kidney injury.Elderly (65+)` — matches reaction_stratification.by_age_band.Acute kidney injury.Elderly (65+)
[^F080]: `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)#key#embedded` — matches reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)#key#embedded (+10 more)
[^F081]: `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)` — matches reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64) (+1 more)
[^F082]: `reaction_stratification.by_age_band.Acute kidney injury.Not reported` — matches reaction_stratification.by_age_band.Acute kidney injury.Not reported (+5 more)
[^F083]: `reaction_stratification.by_age_band.Drug ineffective.Adult (18-64)` — matches reaction_stratification.by_age_band.Drug ineffective.Adult (18-64) (+6 more)
[^F084]: `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)#key#embedded` — matches reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)#key#embedded (+10 more)
[^F085]: `reaction_stratification.by_age_band.Drug ineffective.Not reported` — matches reaction_stratification.by_age_band.Drug ineffective.Not reported (+3 more)
[^F086]: `reaction_stratification.by_age_band.Drug ineffective.Not reported` — matches reaction_stratification.by_age_band.Drug ineffective.Not reported (+3 more)
[^F087]: `reaction_analysis.by_occurrence.Off label use` — matches reaction_analysis.by_occurrence.Off label use (+6 more)
[^F088]: `reaction_stratification.by_age_band.Hypotension.Adult (18-64)` — matches reaction_stratification.by_age_band.Hypotension.Adult (18-64) (+2 more)
[^F089]: `reaction_stratification.by_age_band.Hypotension.Not reported` — matches reaction_stratification.by_age_band.Hypotension.Not reported (+4 more)
[^F090]: `reaction_stratification.by_age_band.Drug interaction.Adult (18-64)` — matches reaction_stratification.by_age_band.Drug interaction.Adult (18-64)
[^F091]: `reaction_analysis.by_case.Diarrhoea` — matches reaction_analysis.by_case.Diarrhoea (+4 more)
[^F092]: `reaction_stratification.by_age_band.Dyspnoea.Adult (18-64)` — matches reaction_stratification.by_age_band.Dyspnoea.Adult (18-64) (+2 more)
[^F093]: `reaction_analysis.by_case.Medication error` — matches reaction_analysis.by_case.Medication error (+6 more)
[^F094]: `reaction_stratification.by_age_band.Bradycardia.Adult (18-64)` — matches reaction_stratification.by_age_band.Bradycardia.Adult (18-64)
[^F095]: `reaction_stratification.by_age_band.Bradycardia.Elderly (65+)` — matches reaction_stratification.by_age_band.Bradycardia.Elderly (65+) (+1 more)
[^F096]: `reaction_stratification.by_age_band.Hypotension.Not reported` — matches reaction_stratification.by_age_band.Hypotension.Not reported (+4 more)
[^F097]: `reaction_stratification.by_age_band.Dizziness.Elderly (65+)` — matches reaction_stratification.by_age_band.Dizziness.Elderly (65+)
[^F098]: `reaction_stratification.by_age_band.Dyspnoea.Adult (18-64)` — matches reaction_stratification.by_age_band.Dyspnoea.Adult (18-64) (+2 more)
[^F099]: `reaction_analysis.by_occurrence.Bradycardia` — matches reaction_analysis.by_occurrence.Bradycardia (+4 more)
[^F100]: `reaction_analysis.by_occurrence.Fall` — matches reaction_analysis.by_occurrence.Fall (+2 more)
[^F101]: `reaction_stratification.by_sex.Drug ineffective.Female` — matches reaction_stratification.by_sex.Drug ineffective.Female
[^F102]: `reaction_stratification.by_age_band.Drug ineffective.Adult (18-64)` — matches reaction_stratification.by_age_band.Drug ineffective.Adult (18-64) (+6 more)
[^F103]: `reaction_stratification.by_sex.Hypotension.Male` — matches reaction_stratification.by_sex.Hypotension.Male
[^F104]: `reaction_stratification.by_sex.Dyspnoea.Female` — matches reaction_stratification.by_sex.Dyspnoea.Female (+1 more)
[^F105]: `reaction_analysis.by_occurrence.Medication error` — matches reaction_analysis.by_occurrence.Medication error (+6 more)
[^F106]: `reaction_stratification.by_sex.Fatigue.Female` — matches reaction_stratification.by_sex.Fatigue.Female
[^F107]: `reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64)` — matches reaction_stratification.by_age_band.Acute kidney injury.Adult (18-64) (+1 more)
[^F108]: `outcomes.total` — matches outcomes.total (+1 more)
[^F109]: `outcomes.counts.unknown` — matches outcomes.counts.unknown
[^F110]: `outcomes.counts.recovered/resolved` — matches outcomes.counts.recovered/resolved
[^F111]: `outcomes.counts.recovering/resolving` — matches outcomes.counts.recovering/resolving
[^F112]: `outcomes.counts.not recovered/not resolved/ongoing` — matches outcomes.counts.not recovered/not resolved/ongoing
[^F113]: `outcomes.counts.fatal` — matches outcomes.counts.fatal
[^F114]: `summary_stats.expedited_15day_alert_cases` — matches summary_stats.expedited_15day_alert_cases (+1 more)
[^F115]: `summary_stats.non_expedited_cases` — matches summary_stats.non_expedited_cases (+1 more)
[^F116]: `alert_cases.alert_fatal_count` — matches alert_cases.alert_fatal_count
[^F117]: `alert_cases.alert_non_fatal_count` — matches alert_cases.alert_non_fatal_count
[^F118]: `summary_stats.expedited_15day_alert_cases#key#embedded` — matches summary_stats.expedited_15day_alert_cases#key#embedded (+2 more)
[^F119]: `alert_cases.sample_listing[0].age` — matches alert_cases.sample_listing[0].age (+2 more)
[^F120]: `alert_cases.sample_listing[1].age` — matches alert_cases.sample_listing[1].age
[^F121]: `alert_cases.sample_listing[3].age` — matches alert_cases.sample_listing[3].age
[^F122]: `alert_cases.sample_listing[4].age` — matches alert_cases.sample_listing[4].age
[^F123]: `alert_cases.sample_listing[5].age` — matches alert_cases.sample_listing[5].age
[^F124]: `alert_cases.sample_listing[6].age` — matches alert_cases.sample_listing[6].age
[^F125]: `alert_cases.sample_listing[7].age` — matches alert_cases.sample_listing[7].age (+1 more)
[^F126]: `alert_cases.sample_listing[4].case_id#day` — matches alert_cases.sample_listing[4].case_id#day (+1 more)
[^F127]: `alert_cases.sample_listing[10].age` — matches alert_cases.sample_listing[10].age
[^F128]: `alert_cases.sample_listing[11].age` — matches alert_cases.sample_listing[11].age
[^F129]: `alert_cases.sample_listing[12].age` — matches alert_cases.sample_listing[12].age
[^F130]: `alert_cases.sample_listing[9].case_id#month` — matches alert_cases.sample_listing[9].case_id#month (+1 more)
[^F131]: `monthly_trends.months_covered` — matches monthly_trends.months_covered (+1 more)
[^F132]: `monthly_trends.by_month.2025-07` — matches monthly_trends.by_month.2025-07 (+1 more)
[^F133]: `monthly_trends.by_month.2024-12` — matches monthly_trends.by_month.2024-12 (+2 more)
[^F134]: `monthly_trends.mean_cases_per_month` — matches monthly_trends.mean_cases_per_month
[^F135]: `monthly_trends.by_month.2025-01#key#month` — matches monthly_trends.by_month.2025-01#key#month (+7 more)
[^F136]: `monthly_trends.by_month.2025-01` — matches monthly_trends.by_month.2025-01 (+1 more)
[^F137]: `monthly_trends.by_month.2025-02#key#month` — matches monthly_trends.by_month.2025-02#key#month (+5 more)
[^F138]: `monthly_trends.by_month.2025-02` — matches monthly_trends.by_month.2025-02
[^F139]: `monthly_trends.by_month.2025-03#key#month` — matches monthly_trends.by_month.2025-03#key#month (+2 more)
[^F140]: `monthly_trends.by_month.2025-03` — matches monthly_trends.by_month.2025-03 (+1 more)
[^F141]: `monthly_trends.by_month.2025-04#key#month` — matches monthly_trends.by_month.2025-04#key#month (+2 more)
[^F142]: `monthly_trends.by_month.2025-04` — matches monthly_trends.by_month.2025-04
[^F143]: `monthly_trends.by_month.2025-05` — matches monthly_trends.by_month.2025-05
[^F144]: `monthly_trends.by_month.2025-06` — matches monthly_trends.by_month.2025-06
[^F145]: `monthly_trends.by_month.2025-08` — matches monthly_trends.by_month.2025-08 (+1 more)
[^F146]: `monthly_trends.by_month.2025-09#key#month` — matches monthly_trends.by_month.2025-09#key#month (+1 more)
[^F147]: `monthly_trends.by_month.2025-09` — matches monthly_trends.by_month.2025-09
[^F148]: `monthly_trends.by_month.2025-10` — matches monthly_trends.by_month.2025-10
[^F149]: `monthly_trends.by_month.2025-01#key#month` — matches monthly_trends.by_month.2025-01#key#month (+7 more)
[^F150]: `demographics.countries.Spain` — matches demographics.countries.Spain
[^F151]: `monthly_trends.by_month.2025-09#key#month` — matches monthly_trends.by_month.2025-09#key#month (+1 more)
[^F152]: `monthly_trends.by_month.2025-04#key#month` — matches monthly_trends.by_month.2025-04#key#month (+2 more)
[^F153]: `monthly_trends.by_month.2025-03#key#month` — matches monthly_trends.by_month.2025-03#key#month (+2 more)
[^F154]: `monthly_trends.by_month.2025-02#key#month` — matches monthly_trends.by_month.2025-02#key#month (+5 more)
[^F155]: `reaction_analysis.by_occurrence.Medication error` — matches reaction_analysis.by_occurrence.Medication error (+5 more)
[^F156]: `safety_actions.action_count` — matches safety_actions.action_count
[^F157]: `data_quality.finding_count` — matches data_quality.finding_count (+1 more)
[^F158]: `data_quality.severity_counts.warning` — matches data_quality.severity_counts.warning
[^F159]: `data_quality.severity_counts.info` — matches data_quality.severity_counts.info
[^F160]: `case_index.indexed_case_count` — matches case_index.indexed_case_count
[^F161]: `case_index.indexed_row_count` — matches case_index.indexed_row_count
[^F162]: `case_index.sample_listing[21].receivedate#day` — matches case_index.sample_listing[21].receivedate#day (+1 more)
[^F163]: `case_index.sample_listing[0].patient_patientonsetage` — matches case_index.sample_listing[0].patient_patientonsetage (+2 more)
[^F164]: `case_index.sample_listing[1].patient_patientonsetage` — matches case_index.sample_listing[1].patient_patientonsetage
[^F165]: `case_index.sample_listing[3].patient_patientonsetage` — matches case_index.sample_listing[3].patient_patientonsetage (+1 more)
[^F166]: `case_index.sample_listing[4].patient_patientonsetage` — matches case_index.sample_listing[4].patient_patientonsetage (+1 more)
[^F167]: `case_index.sample_listing[5].patient_patientonsetage` — matches case_index.sample_listing[5].patient_patientonsetage
[^F168]: `case_index.sample_listing[6].patient_patientonsetage` — matches case_index.sample_listing[6].patient_patientonsetage
[^F169]: `case_index.sample_listing[7].patient_patientonsetage` — matches case_index.sample_listing[7].patient_patientonsetage (+1 more)
[^F170]: `case_index.sample_listing[4].safetyreportid#day` — matches case_index.sample_listing[4].safetyreportid#day (+2 more)
[^F171]: `case_index.sample_listing[10].patient_patientonsetage` — matches case_index.sample_listing[10].patient_patientonsetage
[^F172]: `case_index.sample_listing[11].patient_patientonsetage` — matches case_index.sample_listing[11].patient_patientonsetage
[^F173]: `case_index.sample_listing[12].patient_patientonsetage` — matches case_index.sample_listing[12].patient_patientonsetage
[^F174]: `case_index.sample_listing[9].safetyreportid#month` — matches case_index.sample_listing[9].safetyreportid#month (+1 more)
