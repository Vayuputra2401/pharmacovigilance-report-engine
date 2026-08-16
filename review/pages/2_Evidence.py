"""
Evidence inspector.

Shows the three things that make a generated sentence auditable: which analyses the section
declared, the exact context assembled from them, and the flattened facts every figure resolves
against. Being able to show precisely what the model saw is part of the audit trail.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st  # noqa: E402

st.set_page_config(page_title="Evidence", page_icon="🔎", layout="wide")
st.title("Evidence, context and traceability")

pipeline = st.session_state.get("pipeline")
if pipeline is None:
    st.info("No run in progress. Start one on the main page.")
    st.stop()

section_id = st.selectbox(
    "Section",
    [s.id for s in pipeline.config.sections],
    format_func=lambda sid: pipeline.sections[sid].title,
)
section_config = pipeline.config.section(section_id)
evidence = pipeline.scoped_evidence(section_id)
ledger = pipeline.ledger_for(section_id)

st.caption(
    f"This section declared **{', '.join(section_config.requires_analysis)}**. "
    f"Of the {len(pipeline.packet.available())} analyses computed for this report, only those "
    f"reach the model — {len(ledger)} individual facts."
)

packet_tab, context_tab, facts_tab, config_tab = st.tabs(
    ["Scoped packet", "Assembled context", "Fact ledger", "Section config"]
)

with packet_tab:
    st.caption("Exactly what was serialised into the model's system message. Nothing else was sent "
               "— not the raw dataset, and not any other section's evidence.")
    st.json(evidence, expanded=False)

with context_tab:
    st.caption("The complete prompt, reproduced verbatim. Report preamble, section instruction, "
               "scoped packet, task.")
    st.code(pipeline.prompt_preview(section_id), language="text")

with facts_tab:
    st.caption("The flattened index every figure in this section is resolved against. A numeral "
               "absent from this table blocks the section.")
    query = st.text_input("Filter paths", placeholder="e.g. reaction")
    rows = [
        {"Evidence path": path, "Value": str(value)}
        for path, value in sorted(ledger.facts.items())
        if not query or query.lower() in path.lower()
    ]
    st.dataframe(rows, width="stretch", hide_index=True, height=460)

    st.divider()
    st.caption("Resolve an arbitrary figure against this section's packet — the same check the "
               "gate applies.")
    probe = st.text_input("Figure", placeholder="1024")
    if probe:
        result = ledger.resolve(probe)
        if result.supported:
            st.success(f"Resolved · {result.kind} · {result.explanation}")
            st.write(result.paths)
        else:
            st.error("Not supported by this section's evidence — this figure would block the "
                     "section from export.")

with config_tab:
    st.caption("This section is defined entirely by configuration. Adding a section, or a whole "
               "report type, means editing YAML — not the pipeline.")
    st.code(
        f"- id: {section_config.id}\n"
        f"  title: {section_config.title}\n"
        f"  requires_analysis:\n"
        + "".join(f"    - {name}\n" for name in section_config.requires_analysis)
        + f"  instruction: |\n"
        + "".join(f"    {line}\n" for line in section_config.instruction.strip().splitlines()),
        language="yaml",
    )
    st.caption(f"Source: `{os.path.relpath(pipeline.config.source_path, PROJECT_ROOT)}`")
