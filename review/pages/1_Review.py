"""
Human approval gate.

Nothing exports until every section is both grounded and approved here. A reviewer may reject prose
the verifier accepted; a reviewer may not approve prose the verifier rejected. Edits are re-verified
on save, so a manual correction is held to the same standard as generated text.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st  # noqa: E402

from pader.config.settings import OUTPUT_DIR  # noqa: E402
from pader.generation.pipeline import ReviewState  # noqa: E402
from pader.render import ExportBlocked, export  # noqa: E402

st.set_page_config(page_title="Review", page_icon="✓", layout="wide")
st.title("Section review and sign-off")

pipeline = st.session_state.get("pipeline")
if pipeline is None:
    st.info("No run in progress. Start one on the main page.")
    st.stop()

section_id = st.selectbox(
    "Section",
    [s.id for s in pipeline.config.sections],
    format_func=lambda sid: (
        ("🟢 " if pipeline.sections[sid].grounded else "🔴 ") + pipeline.sections[sid].title
    ),
)
section = pipeline.sections[section_id]
report = section.grounding

if not section.text:
    st.warning("This section has not been generated.")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Grounding", "PASS" if section.grounded else "FAIL")
c2.metric("Numerals resolved",
          f"{report.resolved_count}/{len(report.claims)}" if report else "—")
c3.metric("Review state", section.review.value.title())

if section.fell_back:
    st.warning(f"Produced by the deterministic renderer rather than the model — {section.error}")

if report and not section.grounded:
    st.error("This section cannot be approved until it is grounded.")
    for claim in report.unsupported:
        st.write(f"- Unsupported figure **{claim.numeral}** in: _{claim.sentence[:180]}_")
    for violation in report.violations:
        st.write(f"- **{violation.code}** — {violation.reason}")
        st.caption(f"matched “{violation.matched_text}” in: {violation.sentence[:180]}")

st.divider()
editor, evidence = st.columns([3, 2])

with editor:
    st.subheader("Narrative")
    edited = st.text_area("Section text", value=section.text, height=460,
                          label_visibility="collapsed", key=f"text_{section_id}")
    note = st.text_input("Reviewer note (optional)", value=section.reviewer_note,
                         key=f"note_{section_id}")

    b1, b2, b3 = st.columns(3)
    if b1.button("Save and re-verify", width="stretch"):
        pipeline.revise_section(section_id, edited, note)
        st.rerun()

    if b2.button("Approve", type="primary", width="stretch",
                 disabled=not section.grounded):
        pipeline.set_review(section_id, ReviewState.APPROVED, note)
        st.rerun()

    if b3.button("Flag", width="stretch"):
        pipeline.set_review(section_id, ReviewState.FLAGGED, note)
        st.rerun()

    st.divider()
    st.caption(
        "Regenerate this section alone. Sections are independent — each is generated from its own "
        "scoped packet, so re-running one cannot disturb another's figures or its approval."
    )
    steer = st.text_area(
        "Optional steer for this regeneration", height=68, key=f"steer_{section_id}",
        placeholder="e.g. Lead with the outcome distribution rather than the frequency table.",
        help="Appended to the task message. It cannot introduce figures — the evidence packet is "
             "unchanged, and the output is verified against it either way.",
    )
    if st.button("Regenerate section", width="stretch"):
        with st.spinner("Regenerating…"):
            pipeline.generate_section(section_id, custom_instruction=steer or None)
        st.rerun()

with evidence:
    st.subheader("Figures traced to evidence")
    if report and report.claims:
        st.dataframe(
            [
                {
                    "Figure": claim.numeral,
                    "Status": "resolved" if claim.supported else "UNSUPPORTED",
                    "Evidence path": claim.resolution.paths[0] if claim.resolution.paths else "—",
                    "How": claim.resolution.kind,
                }
                for claim in report.claims
            ],
            width="stretch", hide_index=True, height=430,
        )
    else:
        st.caption("This section states no figures.")

st.divider()
st.subheader("Export")

blocked, pending = pipeline.blocked_sections(), pipeline.pending_sections()
if blocked:
    st.error(f"Blocked by grounding: {', '.join(blocked)}")
if pending:
    st.warning(f"Awaiting approval: {', '.join(pending)}")
if not blocked and not pending:
    st.success("All sections grounded and approved.")

e1, e2 = st.columns([1, 3])
if e1.button("Export report", type="primary", disabled=bool(blocked or pending)):
    try:
        written = export(pipeline, OUTPUT_DIR)
        st.success("Written:\n\n" + "\n".join(f"- `{p}`" for p in written.values()))
    except ExportBlocked as exc:
        st.error(str(exc))

e2.caption(
    "Export writes Markdown, HTML, DOCX and PDF, each carrying the provenance block and the "
    "evidence-trace appendix. It refuses while any section is blocked or pending."
)
