"""Run one sample request in the terminal (no API key needed):  python try_workflow.py"""
from Src.workflow import build_graph, new_thread_id, run

request = {"employee_id": "E1043", "item": "Monitor",
           "justification": "Second screen for code review", "duration_months": "12"}
result = run(build_graph(), new_thread_id(), form=request)["result"]
print("Outcome:", result["outcome"])
print("Route:", result["route"])
print("Reason:", result["explanation"])
print("Evidence:", *result["evidence"], sep="\n  - ")
