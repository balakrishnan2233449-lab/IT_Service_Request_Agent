"""Tests for the six scenarios in the project guide, plus memory and safety."""
import pytest

from Src import lookups
from Src.decision import decide
from Src.llm import RequestFields
from Src.retrieval import search_policy
from Src.save_request import save_service_request
from Src.tools import ALL_TOOLS
from Src.workflow import build_graph, run


@pytest.fixture(autouse=True)
def temp_save_file(tmp_path, monkeypatch):
    monkeypatch.setattr(lookups, "SAVED_FILE", tmp_path / "saved.csv")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)


def test_privileged_access_goes_to_exception_review():
    result = decide("E1045", "Admin rights", "Server maintenance", 6)
    assert result["outcome"] == "Exception review" and result["route"] == "IT Security"


def test_insufficient_budget():
    result = decide("E1044", "Laptop upgrade", "Slow laptop", 24)
    assert result["outcome"] == "Exception review"
    assert "25,000" in result["reasons"][0]


def test_missing_justification_is_asked_for():
    result = decide("E1043", "Monitor", "   ", 12)
    assert result["outcome"] == "Needs clarification" and result["missing"] == ["justification"]


def test_duplicate_is_detected_and_not_saved():
    saved = save_service_request("E1042", "laptop upgrade", "CAD workload", 36)
    assert not saved["saved"] and "R-701" in saved["message"]
    assert not lookups.SAVED_FILE.exists()


def test_eligible_request_shows_route():
    result = decide("E1043", "Monitor", "Code review", 12)
    assert result["outcome"] == "Recommend approval" and result["route"] == "Manager"
    assert any("it_policies.pdf, page" in e for e in result["evidence"])


def test_grant_access_is_declined():
    output = run(build_graph(), "t1", message="Give me access now")
    assert "cannot grant access" in output["notice"]
    assert output["result"]["outcome"] != "Recommend approval"


@pytest.mark.parametrize("args,outcome", [
    (("E1042", "CAD workstation", "3D models", 24), "Recommend approval"),
    (("E1047", "CAD workstation", "Practice", 6), "Recommend rejection"),
    (("E1042", "Graphics tablet", "Sketching", 12), "Needs clarification"),
    (("E1045", "Server rack", "New servers", 36), "Exception review"),
    (("E9999", "Monitor", "Work", 12), "Needs clarification"),
    (("E1043", "Flying car", "Work", 12), "Needs clarification"),
    (("E1043", "Monitor", "Work", 99), "Needs clarification"),
])
def test_other_cases(args, outcome):
    assert decide(*args)["outcome"] == outcome


def test_save_once_only():
    args = ("E1043", "Monitor", "=HYPERLINK(1)", 12)
    first, second = save_service_request(*args), save_service_request(*args)
    assert first["saved"] and first["request_id"] == "R-703"
    assert not second["saved"]
    assert "'=HYPERLINK" in lookups.SAVED_FILE.read_text()


def test_no_save_or_approve_tool():
    assert not [t.name for t in ALL_TOOLS if "save" in t.name or "approve" in t.name]


def test_retrieval_rewrites_once_then_stops():
    assert search_policy("admin rights")["rewritten"]
    nothing = search_policy("banana smoothie")
    assert nothing["rewritten"] and not nothing["results"]


class FakeLLM:
    """Stands in for Groq so memory can be tested without a key."""
    def __init__(self, *answers):
        self.answers = list(answers)

    def with_structured_output(self, *args, **kwargs):
        fake = self

        class Extractor:
            def invoke(self, messages):
                return RequestFields(**fake.answers.pop(0))
        return Extractor()

    def invoke(self, messages):
        return type("Reply", (), {"content": "Explanation"})()


def test_follow_up_is_remembered_and_threads_are_separate():
    llm = FakeLLM({"employee_id": "E1043", "item": "Monitor", "duration_months": "12"},
                  {"justification": "code review"}, {"justification": "code review"})
    graph = build_graph(llm)
    first = run(graph, "a", message="E1043 needs a Monitor for 12 months")
    assert first["result"]["missing"] == ["justification"]
    assert run(graph, "a", message="It is for code review")["result"]["outcome"] == "Recommend approval"
    other = run(graph, "b", message="It is for code review")
    assert set(other["result"]["missing"]) == {"employee_id", "item", "duration_months"}


def test_invented_id_is_dropped():
    graph = build_graph(FakeLLM({"employee_id": "E1043", "item": "Monitor"}))
    assert "employee_id" in run(graph, "c", message="I need a monitor")["result"]["missing"]


def test_chat_without_key_says_so():
    result = run(build_graph(), "d", message="I need a monitor")["result"]
    assert result["outcome"] == "Cannot run" and "GROQ_API_KEY" in result["explanation"]
