"""Save a PENDING request. Called only by the app after the user clicks. NOT an LLM tool."""
import csv
from datetime import datetime, timezone

from . import lookups
from .decision import SAVABLE, decide

FIELDS = ["request_id", "employee_id", "item", "justification", "duration_months",
          "recommendation", "approval_route", "status", "saved_at"]


def _safe(text):
    """Stop spreadsheet programs running text that looks like a formula."""
    text = " ".join(str(text).split())
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


def save_service_request(employee_id, item, justification, duration_months):
    # Decide again here, so the screen cannot bypass the rules or save a duplicate.
    result = decide(employee_id, item, justification, duration_months)
    if result["outcome"] not in SAVABLE:
        return {"saved": False, "message": f"Not saved. Result is '{result['outcome']}': {' '.join(result['reasons'])}"}

    numbers = [int(r["request_id"].split("-")[-1]) for r in lookups.pending_requests()]
    request_id = f"R-{max(numbers, default=700) + 1}"
    row = dict(zip(FIELDS, [
        request_id, employee_id.strip().upper(), lookups.find_asset(item)["item"], _safe(justification),
        int(duration_months), result["outcome"], result["route"], "Pending",
        datetime.now(timezone.utc).isoformat(timespec="seconds")]))

    path = lookups.SAVED_FILE
    path.parent.mkdir(exist_ok=True)
    is_new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(row)
    return {"saved": True, "request_id": request_id,
            "message": f"Saved {request_id} as PENDING. An approver ({result['route']}) must decide."}
