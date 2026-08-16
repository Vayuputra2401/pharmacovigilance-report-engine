"""
Review workspace — entry point.

    streamlit run review/app.py

Three pages, each earning its place: this one runs the pipeline, `Review` is the human approval
gate the report cannot be exported without, and `Evidence` shows exactly what the model was sent
and what every figure traces back to.
"""

import os
import sys

# Streamlit executes this file directly, so the project root must be on the path before `pader`
# can be imported. (Deliberately above the imports, and deliberately not inside the docstring.)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st  # noqa: E402

from pader.config.settings import (  # noqa: E402
    DATA_DIR,
    available_products,
    available_report_types,
)
from pader.generation import ReportPipeline  # noqa: E402

st.set_page_config(page_title="Safety Report Review", page_icon="⚕", layout="wide")

st.title("Regulatory safety report — review workspace")
st.caption(
    "Analyses are computed in Python. The model narrates them. Every figure it writes is resolved "
    "back to the evidence packet before the section can be approved."
)

datasets = (
    sorted(f for f in os.listdir(DATA_DIR) if f.endswith(".csv"))
    if os.path.isdir(DATA_DIR) else []
)

if not datasets:
    st.error(f"No CSV found in `{DATA_DIR}`. Place an ICSR line listing there to begin.")
    st.stop()

col_a, col_b, col_c, col_d = st.columns(4)
dataset = col_a.selectbox("Dataset", datasets)
report_type = col_b.selectbox("Report type", available_report_types())
product = col_c.selectbox("Product config", available_products())
provider = col_d.selectbox(
    "Provider", ["groq", "offline"],
    help="`offline` renders the evidence packet deterministically — no API key needed.",
)

if provider == "groq" and not os.environ.get("GROQ_API_KEY"):
    st.warning("`GROQ_API_KEY` is not set — generation will fall back to the deterministic "
               "renderer, and each fallback is recorded on the section.")

st.divider()

if st.button("Run pipeline", type="primary"):
    with st.spinner("Loading data, computing analyses, generating sections…"):
        pipeline = ReportPipeline(
            dataset_path=os.path.join(DATA_DIR, dataset),
            report_type=report_type,
            product=product,
            provider=provider,
        )
        pipeline.generate_all()
    st.session_state["pipeline"] = pipeline
    st.success("Generated. Open **Review** in the sidebar to approve sections.")

pipeline = st.session_state.get("pipeline")

if pipeline is None:
    st.info("Configure the run above, then select **Run pipeline**.")
    st.stop()

verdict = pipeline.grounding_summary()
provenance = pipeline.packet.provenance

m1, m2, m3, m4 = st.columns(4)
m1.metric("Cases", f"{pipeline.validation.unique_cases:,}",
          f"from {pipeline.validation.total_rows:,} rows")
m2.metric("Numerals resolved",
          f"{verdict['numerals_resolved']}/{verdict['numerals_total']}")
m3.metric("Sections blocked", len(pipeline.blocked_sections()) or "none")
m4.metric("Awaiting review", len(pipeline.pending_sections()) or "none")

st.divider()
left, right = st.columns([2, 1])

with left:
    st.subheader("Sections")
    for section in pipeline.sections.values():
        icon = "🟢" if section.grounded else "🔴"
        note = " · fell back to deterministic renderer" if section.fell_back else ""
        st.write(
            f"{icon}  **{section.title}** — "
            f"{section.grounding.summary() if section.grounding else 'not generated'}{note}"
        )

with right:
    st.subheader("Provenance")
    st.json(provenance.short(), expanded=True)

if pipeline.validation.unavailable_analyses:
    st.warning("**Unavailable for this dataset**\n\n" +
               "\n".join(f"- {item}" for item in pipeline.validation.unavailable_analyses))
