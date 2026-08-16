# Prompts and context design

Every prompt in this system lives in `pader/config/reports/*.yaml`. There is no prompt text in
Python, and **no numeric literal in any prompt** — `tests/test_config_hygiene.py` fails the build
if one appears.

That test exists because of a specific failure. An earlier version of this system carried lines
like `Quote exact figures: Total ICSR cases (1,024), serious cases (1,023 / 99.9%)` in its system
instruction, transcribed from a sample document. Those figures overrode the evidence packet, so
running the pipeline on a different dataset produced a report that stated one drug's case counts in
a header and another drug's in a table. Figures must reach the model through the evidence packet
and only through the evidence packet.

---

## What is fixed and what is assembled

| Layer | Varies by | Contains |
|---|---|---|
| System preamble | report type | Role, register, and the rules that must hold in every section |
| Section instruction | section | What this section must contain, which tables, which caveats it must state |
| Evidence packet | section × dataset | Only the analyses that section declared in `requires_analysis` |
| Task | section | One line naming the section to write |

Nothing else is sent. Not the raw CSV, not other sections' evidence, not previously generated
sections. A section that receives only the actions analysis cannot misquote a case count, because
it was never shown one.

`python -m pader prompt <section_id>` prints the complete assembled context for any section.

---

## A complete assembled prompt

Captured verbatim from `python -m pader prompt history_actions`. This is the whole of what the
model receives for that section — note how little it is, and note that the packet contains no case
counts at all:

```text
===== SYSTEM =====
You are a regulatory medical writer preparing a Periodic Adverse Drug Experience Report for
submission to the US FDA under 21 CFR 314.80(c)(2).

You are given a scoped evidence packet containing figures already computed from the source
dataset. Your task is to select, order and narrate those figures in formal regulatory prose.

Rules that apply to every section:
- Use only figures present in the packet. Perform no arithmetic of your own; if a derived
  figure such as a percentage is needed and is not in the packet, describe the relationship in
  words instead of computing it.
- Distinguish observation from interpretation. "N cases reported reaction X" is an observation.
  "X was the most frequently reported reaction" is derived analysis. "The increase in X warrants
  review" is interpretation and must be attributed to reviewer judgement, not asserted.
- Never assert causation, a confirmed safety signal, an incidence or prevalence rate, a
  benefit-risk conclusion, or the absence of safety concerns. Spontaneous reporting data has no
  exposure denominator and cannot support these claims.
- Where the packet marks something unavailable, state that it is unavailable and why. Do not
  substitute prior knowledge of the product, its label, or its class.
- Formal register. No conversational openings, no closing summaries of what you just wrote.

SECTION: 7. History of Safety-Related Actions
The packet records whether an actions data source was supplied. If none was, state plainly
that no history-of-actions data was provided for this reporting period and that consequently
no actions are reported — and state that this is a limitation of the supplied data rather
than a positive finding that no actions occurred.

Do not enumerate, infer or give examples of actions. Two or three sentences.

===== EVIDENCE (scoped: safety_actions) =====
{
  "safety_actions": {
    "actions_supplied": false,
    "action_count": 0,
    "actions": [],
    "_note": "No history-of-actions data source was supplied for this reporting period. The
              absence of a data source is not evidence that no actions occurred, and no actions
              may be inferred or exemplified."
  }
}

===== TASK =====
Write the section titled '7. History of Safety-Related Actions' using only the evidence
packet supplied.
```

The `_note` field is doing real work. The regulation requires a statement that no actions were
reported; the risk is the model turning that into "no actions were required", which is a safety
conclusion. The note tells it the difference, and `ABSENCE_OF_RISK` in
`pader/grounding/rules.py` catches it if the instruction is not enough.

---

## Section instructions — PADER

Reproduced from `pader/config/reports/pader.yaml`. Each is preceded by the analyses that section
declares, which is exactly what it receives.

### 1. Reporting Period and Report Identification · `summary_stats`

> Present the report header as a definition list: product, application number, marketing
> authorisation holder, reporting interval, and the case and row counts the interval covers.
> Where a metadata field is marked as not supplied, print it as "Not supplied" — do not
> substitute a plausible value. State that the interval boundaries are the earliest and latest
> receipt dates observed in the dataset rather than an externally assigned period.

### 2. Narrative Summary and Analysis · `summary_stats`, `seriousness_breakdown`, `demographics`, `reaction_analysis`

> Write the executive narrative, in three or four paragraphs, covering: overall case volume and
> the seriousness split; the patient population by sex and age band; the most frequently
> reported Preferred Terms; and the seriousness criteria met.
>
> State the counting unit whenever you quote a reaction figure — the packet reports Preferred
> Terms both by occurrence and by distinct case, and these are different numbers. Say which
> you are using.
>
> Close on what the data does and does not establish. It is appropriate to say that these
> figures characterise reported experience and that assessment of clinical significance rests
> with the reviewer. It is not appropriate to conclude that the profile is favourable,
> unchanged, or free of concern.

### 3. Summary Analysis of Cases · `summary_stats`, `seriousness_breakdown`, `demographics`, `reporters`

> Produce four Markdown tables, each preceded by one sentence of description:
> case volume and seriousness; ICH E2A seriousness criteria; demographic stratification by age
> band and sex; and primary source reporter qualification.
>
> Note explicitly that the seriousness criteria are independent flags and that a single case
> may satisfy several, so the criteria column does not sum to the serious case count.

### 4. Reaction and Adverse Event Analysis · `reaction_analysis`, `outcomes`

> Present Preferred Term frequencies as two tables — one by reaction occurrence and one by
> distinct case — and explain in one sentence why the two differ. Then present the reported
> outcome distribution as a third table.
>
> State that the dataset carries no System Organ Class field, so analysis is presented at
> Preferred Term level only and no SOC grouping has been inferred.
>
> If the packet reports rows excluded for carrying no codeable Preferred Term, state how many
> and why they were excluded.

### 5. Serious Cases and 15-Day Alert Reports · `summary_stats`, `alert_cases`

> Report the number of cases meeting expedited criteria, the fatal and non-fatal split, and the
> number not meeting those criteria. Then reproduce the representative line listing from the
> packet as a Markdown table, preserving case identifiers exactly.
>
> State that the listing is a sample drawn from the full set, giving its size, and that
> expectedness against the approved label is not determinable from this dataset and has
> therefore not been assessed.

### 6. Trends and Important Observations · `monthly_trends`, `demographics`, `reaction_analysis`

> Describe the monthly case receipt pattern using the figures in the packet — peak month,
> lowest month, and mean per month — and note any concentration in the demographic or reaction
> distributions.
>
> Frame every pattern as an observation for review. "Reports of X rose from N in one month to M
> in another" is acceptable; "X represents an emerging signal" is not. Include the standing
> caveat that a numerical pattern does not by itself constitute a safety signal, and that the
> first and last months of the interval may be partial.

### 7. History of Safety-Related Actions · `safety_actions`

Shown in full above.

### 8. Data Quality and Limitations · `data_quality`

> Present each finding from the packet as its own short subsection: what was observed, and what
> it means for interpreting this report. Preserve the finding's severity.
>
> These are matters for reviewer adjudication. Do not resolve them, and do not reassure the
> reader that they are immaterial.

### 9. Case Index and Line Listing · `case_index`

> Describe the master line listing: how many cases and rows it indexes, and which fields it
> carries. Reproduce the sample listing from the packet as a Markdown table.
>
> State the traceability principle explicitly — that every aggregate in this report resolves to
> individual cases through the safety report identifier — and that the sample shown is an
> extract, giving its size relative to the whole.

---

## PSUR — the same machinery, a different instruction set

`pader/config/reports/psur.yaml` is the entire PSUR implementation. It reuses every analysis PADER
uses and changes only the register, the section set, and what the report must disclaim. Its
preamble differs in one substantive rule:

> - This report is prepared from a post-marketing spontaneous dataset only. Where an E2C(R2)
>   element cannot be supported by that data, say so explicitly and name what would be required.

and it carries a `scope_exclusions` block, appended to every section's system instruction:

```yaml
scope_exclusions:
  - Estimated cumulative and interval patient exposure — no exposure or sales data supplied.
  - Cumulative tabulations across prior intervals — no prior-period dataset loaded.
  - Reference Safety Information and labelling reconciliation — no CCDS or product label supplied.
  - Clinical trial and literature case sources — the supplied dataset is post-marketing only.
```

This is why the PSUR conclusion instruction is the strictest in either config — a PSUR conclusion
is exactly where a model reaches for "the benefit-risk balance remains favourable", which nothing
in the data supports:

> Do not state a benefit-risk conclusion, do not recommend that the authorisation continue
> unchanged, and do not state that the safety profile is unchanged or favourable. The
> appropriate closing position is that the interval's reported experience is presented for
> assessment by the qualified person responsible for pharmacovigilance.

`FAVOURABLE_BENEFIT_RISK` in `pader/grounding/rules.py` catches it if the instruction is ignored.
Instructions are guidance; the gate is enforcement.

---

## Design notes

**Why instructions live in YAML rather than in `prompts/*.txt`.** Adding a report type is then
literally one file — structure, section order, evidence requirements, register and disclaimers
travel together and cannot drift apart. `git diff --stat` for the PSUR commit shows one file.

**Why the packet is JSON rather than prose.** The verifier resolves numerals against the same
structure the model was shown. If the packet were prose, "grounded" would mean "appears in some
text I generated earlier", which is not a check.

**Why `_note` and `_unit` fields travel in the packet.** They tell the model how to describe a
figure — which counting unit, what the field does not mean. They are excluded from the fact ledger's
numeric index precisely because they are annotation rather than evidence.

**Why the preamble forbids arithmetic.** Not because models cannot compute, but because a computed
figure is not in the packet and would therefore fail grounding. Rather than let the model produce
prose that gets blocked, the instruction routes it to describing the relationship in words. The
percentages that *are* in the packet were computed in pandas.
