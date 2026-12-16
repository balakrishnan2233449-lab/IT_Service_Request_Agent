"""LangGraph workflow: Understand -> Check -> Retrieve -> Tools -> Decide -> Explain."""
import re
from typing import Any
from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from typing_extensions import NotRequired, TypedDict

from . import llm as llm_module
from . import tools
from .data_loader import DataError
from .decision import REQUIRED, build_result, decide

ACCESS_NOW = re.compile(r"\b(give|grant|enable|approve|provide)\b.*\b(access|rights|it now|my request)\b|\baccess now\b", re.I)
DECLINED = "I cannot grant access or approve requests. I can only check the rules and recommend."


class State(TypedDict):
    message: NotRequired[str]        # chat text for this turn
    form: NotRequired[dict]          # form values for this turn
    fields: NotRequired[dict]        # remembered request (short-term memory)
    notice: NotRequired[str]
    error: NotRequired[str]
    records: NotRequired[dict]
    evidence_check: NotRequired[list]
    result: NotRequired[Any]


def build_graph(llm=None):
    """Pass a fake llm in tests. Without one, Groq is used when a key is set."""

    def model():
        return llm or llm_module.get_llm()

    def understand(state):
        fields = dict(state.get("fields") or {})
        reset = {"error": "", "notice": "", "records": {}, "evidence_check": [], "result": None}
        if state.get("form") is not None:
            return {**reset, "fields": dict(state["form"])}
        message = state.get("message", "")
        notice = DECLINED if ACCESS_NOW.search(message) else ""
        ids = {i.upper() for i in re.findall(r"\bE\d{3,}\b", message, re.I)}
        if len(ids) > 1:
            return {**reset, "notice": notice, "error": "conflict"}
        try:
            fields.update(llm_module.extract_fields(model(), message, fields))
        except llm_module.LLMNotReady as problem:
            return {**reset, "notice": notice, "error": str(problem)}
        except Exception as problem:  # network, quota or model errors
            return {**reset, "notice": notice, "error": f"The LLM call failed ({type(problem).__name__}). Please use the Form."}
        return {**reset, "notice": notice, "fields": fields}

    def after_understand(state):
        return "stop" if state.get("error") else "check"

    def stop(state):
        if state["error"] == "conflict":
            return {"result": build_result("Needs clarification", "Two employee IDs were given. Which one is correct?",
                                           human_review=False)}
        return {"result": build_result("Cannot run", state["error"], human_review=False)}

    def check(state):
        try:
            report = tools.validate_request.invoke(
                {k: str(state["fields"].get(k) or "") for k in REQUIRED})
        except DataError as problem:
            return {"result": build_result("Cannot recommend", str(problem))}
        if report["missing"] or report["invalid"]:
            return {"result": decide(**{k: state["fields"].get(k) for k in REQUIRED})}
        return {}

    def after_check(state):
        return "explain" if state.get("result") else "retrieve"

    def retrieve(state):
        try:
            asset = tools.check_asset_availability.invoke({"item": state["fields"]["item"]})
            query = f"{asset.get('request_type', '')} {state['fields']['item']}"
            found = tools.search_it_policy.invoke({"query": query})["results"]
        except DataError as problem:
            return {"result": build_result("Cannot recommend", str(problem))}
        return {"evidence_check": [{k: c[k] for k in ("section", "page", "grade", "reason")} for c in found]}

    def lookup(state):
        if state.get("result"):
            return {}
        fields, records = state["fields"], {}
        try:
            records["employee"] = tools.get_employee_details.invoke({"employee_id": fields["employee_id"]})
            records["asset"] = tools.check_asset_availability.invoke({"item": fields["item"]})
            records["approval"] = tools.get_approval_route.invoke({"item": fields["item"]})
        except DataError as problem:
            return {"result": build_result("Cannot recommend", str(problem))}
        return {"records": records}

    def decide_node(state):
        if state.get("result"):
            return {}
        return {"result": decide(**{k: state["fields"].get(k) for k in REQUIRED})}

    def explain(state):
        result = dict(state["result"])
        result["explanation"] = " ".join(result["reasons"])
        result["explained_by"] = "Python"
        # Only chat turns use the LLM; the form works fully offline.
        if state.get("form") is None and result["outcome"] not in ("Needs clarification", "Cannot run"):
            try:
                result["explanation"] = llm_module.explain(model(), state["result"])
                result["explained_by"] = "LLM"
            except Exception:
                result["limitations"] = result["limitations"] + ["LLM explanation unavailable; showing Python reasons."]
        return {"result": result}

    graph = StateGraph(State)
    for name, node in [("understand", understand), ("stop", stop), ("check", check), ("retrieve", retrieve),
                       ("lookup", lookup), ("decide", decide_node), ("explain", explain)]:
        graph.add_node(name, node)
    graph.add_edge(START, "understand")
    graph.add_conditional_edges("understand", after_understand, {"stop": "stop", "check": "check"})
    graph.add_conditional_edges("check", after_check, {"explain": "explain", "retrieve": "retrieve"})
    graph.add_edge("retrieve", "lookup")
    graph.add_edge("lookup", "decide")
    graph.add_edge("decide", "explain")
    graph.add_edge("explain", END)
    graph.add_edge("stop", "explain")
    return graph.compile(checkpointer=InMemorySaver())


def new_thread_id():
    return str(uuid4())


def run(graph, thread_id, message=None, form=None):
    """One turn of one conversation."""
    return graph.invoke({"message": message or "", "form": form},
                        config={"configurable": {"thread_id": thread_id}})
