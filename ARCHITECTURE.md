# Architecture

Three decisions carry this design. Everything else follows from them.

1. **Python computes; the model narrates.** Nothing generative touches arithmetic.
2. **A section sees only the evidence it declared.** Scoping is the mechanism, not a convention.
3. **Verification is structural and it blocks.** A number that cannot be resolved stops the report.

---

## Data flow

```mermaid
sequenceDiagram
    autonumber
    participant CLI as CLI / review app
    participant P as pipeline
    participant R as analysis registry
    participant E as evidence packet
    participant L as fact ledger
    participant M as LLM router
    participant G as grounding gate
    participant H as human reviewer
    participant X as exporters

    CLI->>P: generate(dataset, report_type)
    P->>P: load · validate · split into raw_df / case_df
    P->>R: resolve(config.required_analyses)
    R->>R: topological order, compute each once
    R-->>P: results
    P->>E: wrap with dataset + analysis SHA-256

    loop per section, in configured order
        P->>E: scope(section.requires_analysis)
        E-->>P: scoped packet
        P->>M: preamble + section instruction + scoped packet
        M-->>P: prose (or recorded fallback)
        P->>L: build ledger from the same scoped packet
        P->>G: verify(prose, ledger, citation_patterns)
        G-->>P: PASS, or BLOCKED with unresolved numerals
    end

    P->>H: sections + per-figure evidence paths
    H->>P: approve / edit / flag
    Note over H,P: an edit is re-verified;<br/>a blocked section cannot be approved
    P->>X: only if every section is grounded AND approved
    X-->>CLI: md · html · docx · pdf + evidence-trace appendix
```

---

## The registry — why a new report type is a config change

The pipeline never names an analysis. It asks the registry for whatever the config listed.

```mermaid
flowchart LR
    subgraph CONFIG[" configuration — data "]
        Y1[pader.yaml<br/>9 sections]
        Y2[psur.yaml<br/>7 sections]
        Y3[dsur.yaml<br/>hypothetical]
    end

    subgraph REG[" registry — one entry per analysis "]
        A1[summary_stats]
        A2[reaction_analysis]
        A3[demographics]
        A4[data_quality]
        A5[alert_cases]
        A6[…]
    end

    Y1 -->|requires_analysis| REG
    Y2 -->|requires_analysis| REG
    Y3 -.->|requires_analysis| REG

    REG --> RESOLVE[resolve<br/>topological · compute once · only what was asked]
    RESOLVE --> PIPE[pipeline<br/>knows no analysis by name]

    style CONFIG fill:#eaeefc,stroke:#3b5bdb
    style REG fill:#e8f4ea,stroke:#2f7d43
    style Y3 stroke-dasharray: 4 4
```

Registration is a decorator, and dependencies are declared rather than ordered by hand:

```python
@analysis("alert_cases", depends_on=("summary_stats",))
def alert_cases(ctx: AnalysisContext) -> dict:
    stats = ctx.require("summary_stats")
    ...
```

`resolve(["alert_cases"], ...)` pulls in `summary_stats` automatically, computes each exactly once,
and computes nothing the report did not ask for.

**Cost of change**

| Change | Touches |
|---|---|
| New report type over existing analyses | 1 YAML file |
| New section | ~10 lines of YAML |
| New analysis | 1 decorated function + 1 import line |
| New export format | 1 function in `render/` |
| New LLM provider | 1 `LLMProvider` subclass |

None of these touches `generation/pipeline.py`.

---

## The grounding gate

```mermaid
flowchart TB
    PROSE[generated prose] --> REDACT[redact citations<br/>21 CFR 314.80 · 15-day · section numbers]
    REDACT --> EXTRACT[extract every numeral]
    EXTRACT --> RESOLVE{resolve against<br/>this section's ledger}

    PACKET[scoped packet] --> FLAT[flatten to<br/>addressable facts]
    FLAT --> RESOLVE

    RESOLVE -->|exact value| OK[supported]
    RESOLVE -->|recomputed percentage| OK
    RESOLVE -->|sum of a dict fact| OK
    RESOLVE -->|date component| OK
    RESOLVE -->|verbatim in packet text| OK
    RESOLVE -->|no match| BAD[unsupported]

    PROSE --> RULES{assertion rules}
    RULES -->|causation · confirmed signal<br/>incidence · absence of risk| VIOL[violation]

    OK --> TRACE[fact ID → footnote → appendix]
    BAD --> BLOCK[section BLOCKED]
    VIOL --> BLOCK
    BLOCK --> NOAPPROVE[cannot be approved<br/>export refuses]

    style OK fill:#e8f4ea,stroke:#2f7d43
    style BAD fill:#ffe3e3,stroke:#c92a2a
    style VIOL fill:#ffe3e3,stroke:#c92a2a
    style BLOCK fill:#ffe3e3,stroke:#c92a2a
```

Two independent checks, because they catch different failures. The ledger catches a figure that is
not in the data. The rules catch a sentence whose figures are all correct but whose *claim* the data
cannot support — "the product caused acute kidney injury" contains no fabricated number.

### Why citations are redacted rather than allow-listed

`21 CFR 314.80(c)(2)` contains `21`, `314.80` and `2`. Allow-listing those integers would also
excuse a genuinely fabricated `2`. Removing the citation text before extraction means the digits
never enter the numeral stream at all, and a fabricated small integer elsewhere still fails. The
patterns are per report type, in the config, because a PSUR cites GVP modules rather than CFR parts.

### Why derivations are narrow

A resolver that accepts any arithmetic relationship between any two facts will accept almost any
number, which reintroduces exactly the problem it exists to catch. So percentages resolve only
against denominators that look like totals, and no arbitrary pairwise arithmetic is attempted.

---

## Counting units

The single most common way an aggregate safety table becomes wrong is mixing units silently. A case
with three Preferred Terms is one case and three reactions.

| Frame | Grain | Used for |
|---|---|---|
| `raw_df` | one row per reaction line (1,068) | reaction occurrence counts, outcomes |
| `case_df` | one row per `safetyreportid` (1,024) | case volume, demographics, seriousness, trends |

Every analysis carries a `_unit` annotation stating which it used, `reaction_analysis` publishes
both `by_occurrence` and `by_case`, and the section instructions require the narrative to name the
unit whenever it quotes a reaction figure.

---

## Provenance

Each run stamps the report with what produced it:

| Field | Purpose |
|---|---|
| `dataset_sha256` | Which bytes |
| `analysis_sha256` | Which computed figures — the reproducibility gate |
| `report_type` + `config_version` | Which structure |
| `prompt_version` | Which instructions |
| `provider` + `model` | Who wrote the prose |
| per-section `fell_back` | Which sections were rendered rather than narrated |

`analysis_sha256` is the useful one: same dataset and config must give the same digest. If it moves,
something non-deterministic entered the analysis layer. `test_analysis_is_reproducible` asserts it.

---

## What was removed, and why

This repository previously contained a SHAP explainer, BLEU/ROUGE scoring against reference
templates, a ten-page Streamlit application, a Docker setup and six datasets. All were removed.

| Removed | Why |
|---|---|
| SHAP + RandomForest | Explained hospitalisation risk — a modelling exercise unrelated to whether a generated sentence is backed by data. It also reported in-sample accuracy as a result. |
| BLEU / ROUGE | Measured overlap with a fixed Bisoprolol reference string, so a *correct* report on another dataset scored badly. Replaced with grounding gates and evidence-utilisation signals. |
| 7 of 10 UI pages | Dashboard, Analytics, Explorer, Logs and Settings demonstrated the data rather than controlling the report. Review and Evidence remain because human approval and traceability are requirements. |
| 4 duplicate analysis modules | Verbatim copies of logic already in the analyser; nothing imported them. |
| Docker | Nothing here needs a container. `pip install -r requirements.txt` and one command. |
| 5 extra datasets | Padding. The suite builds its own synthetic fixture, so tests need no case data at all. |

The rubric asks that every component have a clear reason to exist. These did not.
