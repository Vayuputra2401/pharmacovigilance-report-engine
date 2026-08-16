# Version 1 — implemented

Version 1 was optional and offered a menu: *"Pick whatever's interesting to you."* Rather than pick
one, the reusability items were built into Version 0's structure, because retrofitting them later
would have meant rewriting the pipeline — which is precisely the failure mode the exercise is
testing for.

This document maps each item from the challenge brief to where it lives and how to verify it.

---

## 1. Section dependencies

> *"each report section declares what evidence/analyses it needs, so sections and analyses are
> decoupled and reusable"*

Every section declares `requires_analysis`. The pipeline resolves those names against the registry,
computes the union once, and hands each section only its own subset.

```yaml
- id: history_actions
  title: 7. History of Safety-Related Actions
  requires_analysis:
    - safety_actions          # and nothing else
```

**Where** `pader/analysis/registry.py`, `pader/evidence/packet.py::EvidencePacket.scope`
**Verify** `python -m pader prompt history_actions` — the packet contains no case counts, so the
section cannot misquote one. `tests/test_pipeline.py::TestEvidenceScoping` asserts it.

---

## 2. Configurable instructions

> *"different report types/sections carry their own generation rules instead of one global prompt"*

Two layers. A `system_preamble` per report type carries role, register and invariant rules; each
section carries its own `instruction`. Both live in the report YAML — there is no prompt text in
Python.

PSUR's preamble differs substantively from PADER's (it must name unsupportable E2C(R2) elements),
and its `scope_exclusions` block is appended to every section instruction.

**Where** `pader/config/reports/*.yaml`, `pader/generation/builder.py`
**Verify** [PROMPTS.md](PROMPTS.md), or `python -m pader prompt <section> --report-type psur`

---

## 3. Reusable analyses

> *"the same 'serious case count' logic serving multiple report types"*

Exactly this. `summary_stats` computes the serious/non-serious split once and serves both report
types. Eleven of the twelve registered analyses are shared between PADER and PSUR.

**Where** `pader/analysis/core.py`
**Verify** `python -m pader report-types` prints each config's analysis list — compare them.
`tests/test_config_hygiene.py::test_report_types_share_analyses` asserts the overlap.

---

## 4. Versioning

> *"track which dataset/analysis/prompt/model produced a given report"*

Every run stamps a `Provenance` record into the packet and renders it into the report itself:

| Field | Answers |
|---|---|
| `dataset_sha256` | which bytes |
| `analysis_sha256` | which computed figures |
| `report_type` + `config_version` | which structure |
| `prompt_version` | which instructions |
| `provider` + `model` | who wrote the prose |
| per-section `fell_back` | which sections were rendered rather than narrated |

`analysis_sha256` is the reproducibility gate: same dataset and config must give the same digest.

**Where** `pader/evidence/packet.py`
**Verify** the *Report Provenance and Verification* table in any generated report.
`tests/test_pipeline.py::test_analysis_is_reproducible` asserts digest stability.

---

## 5. Evidence tracing

> *"click a sentence, see the data behind it"*

Every resolved figure gets a stable fact ID, rendered as a footnote marker beside the figure and
mapped in *Appendix A — Evidence Trace* to its evidence path, value and derivation:

```markdown
Total cases: 1,024[^F002]

| Fact | Value | Evidence path                | Derivation | Cited in |
| F002 | 1,024 | `summary_stats.total_cases`  | exact      | reporting_period, serious_alert_cases |
```

From the evidence path a reviewer reaches the analysis output, and from there the source line
listing by `safetyreportid` — which is the starter guide's stated traceability principle, applied
to every figure rather than only to the case index.

The interactive version is the **Evidence** page of the review app: pick a section, see its scoped
packet, its assembled prompt, its flattened fact ledger, and a probe box that resolves any figure
you type against that section's evidence.

**Where** `pader/render/trace.py`, `review/pages/2_Evidence.py`
**Verify** Appendix A of any generated report.

---

## 6. Evaluation

> *"some way of checking whether a generated report is actually correct, beyond eyeballing it"*

Two mechanisms, because they answer different questions.

**Is this report correct?** — `python -m pader evaluate` runs four hard gates (unresolved numerals,
forbidden assertions, empty sections, fabricated metadata) plus soft signals for sampling
(evidence utilisation, numeral density, fallback rate). Full design in [README](README.md#evaluating-1000-reports).

**Is the checker itself working?** — `tests/test_grounding_redteam.py` injects 12 classes of
corruption into prose the system actually generated and requires every one to be caught:

```
red-team detection: 96/96  (12 corruption types × 8 sections)
false positives:    0/9    (clean sections all pass)
```

A verifier that always passes is worthless *and invisible*. The harness is what makes the 602/602
figure mean something.

**Where** `pader/evaluation/metrics.py`, `tests/test_grounding_redteam.py`

---

## 7. Another report type

> *"anything that stress-tests reusability"*

PSUR (EMA GVP Module VII / ICH E2C(R2)) ships alongside PADER. It is one YAML file: seven sections,
its own register, and a `scope_exclusions` block naming the E2C(R2) elements this dataset cannot
support, so the generated report states them rather than quietly omitting them.

```bash
grep -rin "psur" pader/ --include=*.py    # 3 hits: a docstring, a comment, a usage example
python -m pader generate --report-type psur --provider offline --approve-all
```

No code path branches on report type.

**Where** `pader/config/reports/psur.yaml`
**Verify** `tests/test_pipeline.py::TestSecondReportType`

---

## 8. Section regeneration

> *"section regeneration"*

Sections are independently generable and independently verified. Regenerating one cannot disturb
another's figures or its approval state, because each is built from its own scoped packet. The
review app exposes this per section with an optional steer, which is appended to the task message
and cannot introduce figures — the evidence packet is unchanged and the output is verified either
way.

**Where** `pader/generation/pipeline.py::generate_section`, `review/pages/1_Review.py`
**Verify** CLI `python -m pader prompt <section>`, or the **Regenerate section** control in the
review app.

---

## Not built

Stated plainly, with what each would take.

**Another data source.** Only CSV line listings load. The seam exists — `pader/data_layer/loader.py`
is the only module that touches file format, and everything downstream operates on two DataFrames.
An E2B XML or FAERS-API loader means one new module producing the same frames, and no change
elsewhere.

**Previous-report comparison.** Needs a prior-period dataset, which was not supplied. The
groundwork is there: `analysis_sha256` identifies a prior run's figures, and the analyses already
publish interval counts. Cumulative columns are deliberately *not* emitted as zeros, because that
would misrepresent absent data as observed absence.

**Claim-level citation.** The strongest remaining upgrade to grounding. Asking the model to emit
`{value, fact_path}` pairs rather than free prose would close the value-collision limitation
documented in the README — currently, a figure that collides with a different genuine fact of the
same value resolves cleanly. `TestKnownLimitations` asserts that boundary so it stays visible.

**Persistence.** Review state lives in Streamlit session state, so a browser refresh loses
approvals. Real use needs a review database with an audit log of who approved what and when.
