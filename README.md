# pader — a traceable regulatory safety report generator

Turns an ICSR line listing into a structured, evidence-backed periodic safety report. PADER is the
first report type it knows about, not the thing it is.

The design rests on one rule: **the report can only say what the data supports.** That is enforced,
not asserted — every numeral in generated prose is extracted and resolved against the evidence
packet its section was given, and a figure that cannot be resolved blocks the section from export.

```text
1,068 rows → 1,024 cases → 12 analyses → 9 scoped packets → 9 sections → 602/602 numerals resolved
```

---

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env          # optional — add GROQ_API_KEY to narrate with a model

# one command, raw data to finished report
python -m pader generate --dataset data/Bisoprolol_icsr_sample_1068rows.csv
```

Writes Markdown, HTML, DOCX and PDF to `outputs/`. Without a key, add `--provider offline` to
render deterministically instead of narrating.

By design the export **refuses** until every section is grounded *and* a human has approved it:

```bash
streamlit run review/app.py          # approve sections, then export
python -m pader generate --approve-all   # or auto-approve everything that passed grounding
```

Other entry points:

```bash
python -m pader generate --report-type psur   # second report type, zero extra Python
python -m pader prompt narrative_summary      # the exact context the model is sent
python -m pader verify                        # grounding verdict as JSON, writes nothing
python -m pader evaluate                      # quality gates across datasets × report types
python -m pader analyses                      # what the registry knows
python -m unittest discover -s tests -t .     # 71 tests, no network, no dataset needed
```

---

## Version 1

Version 1 was optional. Rather than pick one item from its menu, the reusability items were built
into Version 0's structure — section dependencies, configurable instructions, reusable analyses,
versioning, evidence tracing, evaluation, a second report type, and section regeneration are all
implemented. [VERSION1.md](VERSION1.md) maps each to where it lives and how to verify it, and
states plainly what was not built.

---

## Architecture

```mermaid
flowchart TB
    CSV[(ICSR line listing)] --> LOAD[loader<br/>normalise representation only]
    LOAD --> VAL[validator<br/>required vs optional fields]
    VAL --> FRAMES[raw_df · case_df<br/>counting units kept separate]

    subgraph DET[" DETERMINISTIC — Python computes every number "]
        FRAMES --> REG{{analysis registry}}
        REG --> A1[summary_stats]
        REG --> A2[reaction_analysis]
        REG --> A3[demographics · outcomes · trends]
        REG --> A4[alert_cases · case_index]
        REG --> A5[data_quality]
    end

    A1 & A2 & A3 & A4 & A5 --> PACKET[evidence packet<br/>+ dataset & analysis SHA-256]

    CFG[/report config YAML<br/>sections · requires_analysis · instructions/] --> SCOPE
    PACKET --> SCOPE[scope to what<br/>this section declared]

    subgraph AI[" GENERATIVE — the model only writes prose "]
        SCOPE --> PROMPT[preamble + section instruction<br/>+ scoped packet]
        PROMPT --> LLM[Groq · Llama 3.3 70B<br/>fallback: deterministic renderer]
    end

    LLM --> VERIFY{grounding gate}
    SCOPE --> LEDGER[fact ledger<br/>flattened addressable facts]
    LEDGER --> VERIFY

    VERIFY -->|unresolved numeral<br/>or forbidden claim| BLOCK[BLOCKED<br/>cannot be approved]
    VERIFY -->|all resolved| HUMAN[human review<br/>approve · edit · flag]
    BLOCK --> HUMAN
    HUMAN -->|approved + grounded| EXPORT[md · html · docx · pdf<br/>+ evidence-trace appendix]
    HUMAN -->|anything pending| REFUSE[export refused]

    style DET fill:#e8f4ea,stroke:#2f7d43
    style AI fill:#eaeefc,stroke:#3b5bdb
    style VERIFY fill:#fff3bf,stroke:#b8860b
    style BLOCK fill:#ffe3e3,stroke:#c92a2a
    style REFUSE fill:#ffe3e3,stroke:#c92a2a
```

```
pader/
├── __main__.py · cli.py      one command from raw data to report
├── config/                   report structure, prompts, product metadata — all data
│   ├── reports/{pader,psur}.yaml
│   └── products/bisoprolol.yaml
├── data_layer/               load and validate; never repairs, never imputes
├── analysis/
│   ├── registry.py           the seam that makes a report type a config change
│   ├── core.py               every number in the report
│   └── quality.py            data-quality findings for reviewer adjudication
├── evidence/
│   ├── packet.py             scoping + provenance fingerprints
│   └── ledger.py             flattened, addressable facts
├── grounding/
│   ├── verifier.py           the gate that blocks
│   └── rules.py              claims the data cannot support
├── generation/               prompt assembly + pipeline orchestration
├── llm/                      provider abstraction + recorded fallback
├── render/                   md · html · docx · pdf + evidence trace
└── evaluation/               gates and signals for judging reports at volume
review/                       3-page Streamlit approval workspace
tests/                        69 tests including the red-team harness
```

---

## Where AI is used, and where it is not

| Task | Who does it | Why |
|---|---|---|
| Counting, deduplicating, bucketing, ranking | **Python** | Exact answers exist. Asking a model to count is strictly worse — slower, costlier, and wrong in ways that look right. |
| Choosing which figures a section should foreground | **Model** | Genuine editorial judgement over a small scoped set. |
| Turning figures into regulatory prose | **Model** | The task language models are actually good at. |
| Deciding whether a sentence is supported | **Python** | A verifier that shares the generator's failure modes verifies nothing. |
| Deciding whether the report ships | **Human** | Regulatory accountability is not delegable. |

The model never sees the dataset. It sees a JSON packet of pre-computed figures scoped to the one
section it is writing. It cannot cite a number it was not given, and every number it does cite is
checked afterwards against that same packet.

**No numeric literal appears anywhere in any prompt.** `tests/test_config_hygiene.py` fails the
build if one does — figures must reach the model through the evidence packet, never through the
instruction.

---

## Prompts

Two layers, split by what varies:

- **System preamble** — per report type, identical across its sections. Role, register, and the
  rules that must never differ: use only packet figures, separate observation from interpretation,
  never assert causation or absence of risk.
- **Section instruction** — per section. What this section must contain, which tables, which
  caveats it is obliged to state.

Both live in `pader/config/reports/*.yaml`. The full text is reproduced in
[PROMPTS.md](PROMPTS.md), and `python -m pader prompt <section>` prints the exact assembled
context — preamble, instruction, scoped packet, task — for any section.

---

## How grounding works

1. **Scope.** Each section declares `requires_analysis`. Only those analyses are serialised into
   its prompt. `history_actions` receives the actions analysis and nothing else — it cannot
   misquote a case count it was never shown.
2. **Ledger.** The same scoped packet is flattened into addressable facts:
   `summary_stats.total_cases → 1024`, `reaction_analysis.by_case.Acute kidney injury → 13`.
3. **Resolve.** Every numeral in the generated prose is extracted and resolved. A numeral passes if
   it is an exact fact value, a percentage *recomputed and checked* against a plausible
   denominator, the sum of a dict-valued fact, a component of a date, or a numeral appearing
   verbatim in the packet's own text. Regulatory citations (`21 CFR 314.80`, `15-day`) are redacted
   before extraction rather than allow-listed, so excusing a citation never excuses a small
   fabricated figure.
4. **Rules.** Separately, sentences are checked for claims the data cannot support — causation,
   confirmed signals, incidence rates, benefit-risk conclusions, "no safety concerns were
   identified". Correct numbers do not make an impermissible claim permissible.
5. **Gate.** Any unresolved numeral or forbidden assertion marks the section `BLOCKED`. A blocked
   section **cannot be approved**, and export refuses. `--force` writes a file stamped
   `DRAFT-NOT-FOR-SUBMISSION`.
6. **Trace.** Every resolved figure gets a fact ID, footnoted in the prose and mapped in
   *Appendix A — Evidence Trace* to its evidence path and derivation.

### It is tested adversarially

A gate that always passes is worthless *and invisible* — the reports look fine and the score reads
100%. So `tests/test_grounding_redteam.py` takes prose the system actually generated, injects 12
classes of corruption, and requires every one to be caught:

```
red-team detection: 96/96  (12 corruption types × 8 sections)
false positives:    0/9    (clean sections all pass)
```

Corruptions span off-by-one, order-of-magnitude, fabricated counts, percentages and case IDs,
smuggled prior knowledge, and six classes of impermissible claim. Numeric corruptions are
ledger-aware — they pick a value the packet provably lacks, so the harness measures detection
rather than coincidence.

---

## Evaluating 1,000 reports

At one report a human reads the output. At a thousand nobody does, so correctness has to be gates
that fail loudly rather than scores that look reassuring. `python -m pader evaluate` runs the
matrix and reports:

| Gate — hard, fails the report | Threshold |
|---|---|
| Unresolved numerals | 0 |
| Forbidden assertions | 0 |
| Empty sections | 0 |
| Fabricated metadata (asserting an identifier config marks absent) | 0 |

| Signal — soft, selects what a human reads | Use |
|---|---|
| Evidence utilisation | Section handed 4 analyses that used 1 — chose well, or ignored its evidence? |
| Numeral density | Near zero means the packet was ignored |
| Fallback rate | Sections silently rendered instead of narrated |
| Analysis fingerprint stability | Same dataset + config must give the same SHA-256 |

Human review then goes where it is worth spending: stratified sampling of the lowest evidence
utilisation and any run that tripped a signal without tripping a gate.

**BLEU and ROUGE are deliberately absent.** Overlap with a fixed reference template rewards mimicry
and penalises a *correct* report on a dataset the template was not written for. An earlier version
of this system scored well on both while carrying figures from the wrong drug.

---

## The Real Test — would this survive PSUR, PBRER, DSUR?

The repository ships two report types. **PSUR is `pader/config/reports/psur.yaml` and nothing
else.** It reuses 11 of the 12 registered analyses, declares its own seven sections, its own
register, and a `scope_exclusions` block naming the E2C(R2) elements this dataset cannot support so
the generated report states them rather than quietly omitting them.

Verify it rather than take it on trust:

```bash
grep -rin "psur" pader/ --include=*.py   # 3 hits: a docstring, a comment, a CLI usage example
python -m pader generate --report-type psur --provider offline --approve-all
```

No code path branches on report type. `tests/test_pipeline.py::TestSecondReportType` asserts a
second report type runs end-to-end and passes grounding on the same machinery; a third would be
one more YAML file.

What a third report type costs:

| Change | Cost |
|---|---|
| New report type reusing existing analyses | 1 YAML file |
| New section in an existing report | ~10 lines of YAML |
| New analysis | one `@analysis`-decorated function + one import |
| New export format | one function in `render/` |
| New LLM provider | one `LLMProvider` subclass |

Nothing on that list touches `generation/pipeline.py`. The pipeline asks the registry for whatever
the config names and drives sections in configured order; it has no knowledge of what analyses
exist or what PADER is.

---

## Known limitations

**Grounding**

- *Value collisions are undetectable.* If a section's packet contains both 10 and 11, prose saying
  11 where it meant 10 resolves cleanly. This is asserted explicitly in
  `TestKnownLimitations.test_collision_with_another_genuine_fact_is_not_detected` so it stays a
  documented boundary rather than a surprise. Closing it needs claim-level citation from the model
  — emitting `{value, fact_path}` pairs — rather than post-hoc numeral extraction.
- *Only numerals are verified.* "The most frequently reported reaction was Hypotension" contains no
  figure. Superlatives and comparatives should be checked against ranking order in the packet; they
  are not yet.
- *The assertion rules are regex.* They catch the standard phrasings and will miss paraphrase. An
  entailment classifier over (sentence, packet) is the right next step; regex is defensible as a
  first cut because its failures are false negatives that a reviewer still sees, not silent passes
  presented as verified.

**Domain scope**

- *Expectedness is out of scope.* Determining whether a reaction is labelled requires the product
  label or CCDS, neither supplied. The report says so rather than guessing, and no section claims
  "unlabelled".
- *No SOC analysis.* The dataset carries Preferred Terms only. No SOC grouping is inferred; the
  report states the omission and its cause.
- *No cumulative columns.* No prior-period dataset is loaded. A cumulative column of zeros would
  misrepresent absent data as observed absence, so none is emitted.
- *Product metadata is configuration, not data.* Application number and MAH are absent from the
  dataset and from `products/bisoprolol.yaml`, so they render as "Not supplied". A report asserting
  a wrong application number is worse than one asserting none.

**Data**

- *The `serious` field has no variance.* All 1,024 cases are flagged serious, so the serious /
  non-serious split carries no information. This is raised as a data-quality finding
  (`SERIOUS_NO_VARIANCE`) for reviewer adjudication rather than silently reported as a result. The
  expedited flag *does* vary (1,023 of 1,024) and is counted separately — the two populations are
  nearly identical here but are not the same thing.
- *`Unknown` is not a Preferred Term.* 172 rows carry it in the PT column. Counting it would make
  "Unknown" the most frequently reported reaction, so it is excluded from rankings — and the
  exclusion, with its count, is stated in the report.
- *Reaction counts are published at both units.* By occurrence and by distinct case, because they
  differ substantially and reporting one as the other is a common way an aggregate table becomes
  wrong.

**Engineering**

- Single dataset, single product, no persistence — pipeline state lives in Streamlit session state,
  so a browser refresh loses approvals. Real use needs a review database with an audit log of who
  approved what and when.
- No retry budget or cost ceiling across a batch run.
- `pdf`/`docx` rendering covers the Markdown subset this system emits, not Markdown generally.

---

## Note on the committed report

`outputs/` was generated with `--provider offline` because no `GROQ_API_KEY` was configured in the
build environment. Every figure is real and fully grounded, but the prose is the deterministic
renderer's rather than the model's — each section says so, and the provenance block records
`provider: offline`. Set a key and re-run for the narrated version; the grounding gate applies
identically either way.

---

## Licence

MIT.
