"""Streamlit screen. It only collects input and shows what the graph returns."""
import streamlit as st

from Src.data_loader import DataError
from Src.decision import SAVABLE
from Src.lookups import list_items
from Src.save_request import save_service_request
from Src.workflow import build_graph, new_thread_id, run

st.set_page_config(page_title="IT Request Decision Support", page_icon="🖥️")


@st.cache_resource
def get_graph():
    return build_graph()


def start_new():
    for key in list(st.session_state):
        del st.session_state[key]


if "thread_id" not in st.session_state:
    st.session_state.thread_id = new_thread_id()
    st.session_state.output = None

st.title("IT Service Request Decision Support")
st.info("This tool gives recommendations only. A human approver makes the decision. All data is synthetic.")
st.button("Start new request", on_click=start_new)

try:
    items = list_items()
except DataError as error:
    st.error(str(error))
    st.stop()

mode = st.radio("How do you want to ask?", ["Form (no API key needed)", "Chat (needs Groq API key)"], horizontal=True)

if mode.startswith("Form"):
    with st.form("request"):
        employee_id = st.text_input("Employee ID (required)", placeholder="E1043")
        item = st.selectbox("Item or access (required)", items, index=None)
        justification = st.text_area("Business justification (required)")
        duration = st.text_input("Duration in months (required, 1 to 36)")
        submitted = st.form_submit_button("Get recommendation")
    if submitted:
        form = {"employee_id": employee_id.strip(), "item": item or "",
                "justification": justification.strip(), "duration_months": duration.strip()}
        st.session_state.output = run(get_graph(), st.session_state.thread_id, form=form)
        st.session_state.saved = None
else:
    st.caption("Example: I am E1043 and need a Monitor for code review for 12 months.")
    message = st.chat_input("Type your request or answer the question")
    if message:
        st.session_state.output = run(get_graph(), st.session_state.thread_id, message=message)
        st.session_state.saved = None

output = st.session_state.output
if not output:
    st.stop()

result, fields = output["result"], output.get("fields", {})
if output.get("notice"):
    st.warning(output["notice"])

st.header("Result")
colour = {"Recommend approval": st.success, "Recommend rejection": st.error, "Cannot run": st.error}
colour.get(result["outcome"], st.warning)(f"**{result['outcome']}**")
st.text(result["explanation"])
st.caption(f"Explanation written by: {result['explained_by']}")
if result["route"]:
    st.write(f"**Approval route:** {result['route']}")
if result.get("details"):
    st.table({"Check": list(result["details"]), "Value": [str(v) for v in result["details"].values()]})


def section(title, lines, empty="None"):
    st.subheader(title)
    st.markdown("\n".join(f"- {line}" for line in lines) if lines else empty)


section("Rules applied", result["rules_applied"])
section("Evidence and source references", result["evidence"])
if output.get("evidence_check"):
    with st.expander("How relevant was each policy section?"):
        for c in output["evidence_check"]:
            st.write(f"**{c['grade']}** — {c['section']} (page {c['page']}). {c['reason']}")
section("Missing information", [m.replace("_", " ") for m in result["missing"]])
section("Limitations and assumptions", result["limitations"] + ["Rules and data are illustrative demo values."])
section("Human review", ["Required: an approver must decide." if result["human_review"]
                         else "Not needed yet. No decision has been requested from an approver."])

if result["outcome"] in SAVABLE:
    st.divider()
    if st.button("Save as PENDING request (this does not approve it)"):
        st.session_state.saved = save_service_request(
            *(fields[k] for k in ("employee_id", "item", "justification", "duration_months")))
    saved = st.session_state.get("saved")
    if saved:
        (st.success if saved["saved"] else st.warning)(saved["message"])
