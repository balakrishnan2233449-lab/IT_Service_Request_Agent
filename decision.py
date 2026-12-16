"""Day 4: the decision rules. Python decides; the LLM never does."""
from .data_loader import DataError
from .lookups import find_asset, find_budget, find_duplicate, find_employee, approval_levels
from .retrieval import search_policy

REQUIRED = {"employee_id": "your employee ID (for example E1042)",
            "item": "the item or access you need",
            "justification": "the business reason",
            "duration_months": "how many months you need it"}
MAX_DURATION = 36  # Illustrative demo rule - confirm with trainer
TYPE_SECTION = {"Hardware": "Hardware policy", "Software": "Software policy",
                "Privileged access": "Privileged access policy"}
SAVABLE = ("Recommend approval", "Exception review")
DISCLAIMER = "This is a recommendation only. Nothing is approved and no access or item is granted."


def validate_request(employee_id="", item="", justification="", duration_months=None):
    """Return missing fields and invalid values. Never fills in a value."""
    values = {"employee_id": employee_id, "item": item,
              "justification": justification, "duration_months": duration_months}
    missing = [name for name, value in values.items() if value is None or not str(value).strip()]
    invalid = []
    if "duration_months" not in missing:
        text = str(duration_months).strip()
        if not text.isdecimal() or not 1 <= int(text) <= MAX_DURATION:
            invalid.append(f"Duration must be a whole number from 1 to {MAX_DURATION} months.")
    return {"missing": missing, "invalid": invalid}


def check_employee_eligibility(employee_role, eligible_roles):
    """True if the role is listed for the item ('All' means every role)."""
    roles = [r.strip().casefold() for r in str(eligible_roles).split(";")]
    return "all" in roles or employee_role.strip().casefold() in roles


def check_asset_availability(available_qty):
    return available_qty > 0


def get_approval_route(cost, levels):
    """First level whose limit covers the cost. None means it is above every limit."""
    for level in levels:
        if cost <= level["max_cost"]:
            return level
    return None


def build_result(outcome, *reasons, **details):
    """Every answer has the same shape."""
    result = {"outcome": outcome, "reasons": list(reasons), "route": None, "rules_applied": [],
              "evidence": [], "missing": [], "limitations": [DISCLAIMER], "human_review": True}
    result.update(details)
    return result


def decide(employee_id="", item="", justification="", duration_months=None):
    """Main decision function."""
    try:
        return _decide(employee_id, item, justification, duration_months)
    except DataError as error:
        return build_result("Cannot recommend", f"Project data problem: {error}")


def _decide(employee_id, item, justification, duration_months):
    check = validate_request(employee_id, item, justification, duration_months)
    if check["missing"] or check["invalid"]:
        reasons = [f"Please give {REQUIRED[name]}." for name in check["missing"]] + check["invalid"]
        return build_result("Needs clarification", *reasons, missing=check["missing"], human_review=False)

    employee, asset = find_employee(employee_id), find_asset(item)
    if not employee:
        return build_result("Needs clarification", f"Employee ID '{employee_id}' was not found. Please check it.",
                            missing=["employee_id"], human_review=False)
    if not asset:
        return build_result("Needs clarification", f"'{item}' is not in the asset list. Please choose a listed item.",
                            missing=["item"], human_review=False)

    duplicate = find_duplicate(employee_id, item)
    if duplicate:
        return build_result("Duplicate request",
                            f"{duplicate['request_id']} for this item is already pending. No new record is needed.",
                            rules_applied=["No two pending requests for the same employee and item"],
                            evidence=[duplicate["_source"]], human_review=False)

    kind, cost = asset["request_type"], asset["unit_cost"]
    budget, levels = find_budget(employee["department"]), approval_levels(kind)
    evidence = [employee["_source"], asset["_source"]]

    # Policy evidence must exist before any recommendation is made.
    found = search_policy(f"{kind} {item}")["results"]
    relevant = [c for c in found if c["grade"] == "Relevant"]
    if TYPE_SECTION.get(kind) not in [c["section"] for c in relevant]:
        return build_result("Cannot recommend", "No relevant policy section was found, so there is not enough evidence.",
                            evidence=evidence)
    evidence += [f"{c['file']}, page {c['page']}, section '{c['section']}'" for c in relevant]
    if not budget or not levels:
        return build_result("Cannot recommend", "The budget or approval limit for this request is missing.",
                            evidence=evidence)
    evidence.append(budget["_source"])

    eligible = check_employee_eligibility(employee["role"], asset["eligible_roles"])
    level = get_approval_route(cost, levels)
    common = {"evidence": evidence, "details": {
        "Department": employee["department"], "Role": employee["role"], "Request type": kind,
        "Cost (INR)": cost, "Department budget (INR)": budget["available_budget"],
        "Role eligible": "Yes" if eligible else "No", "Available quantity": asset["available_qty"]}}

    if kind == "Privileged access":
        note = [] if eligible else [f"Role '{employee['role']}' does not normally get admin rights."]
        return build_result("Exception review", "Privileged access always needs exception review.", *note,
                            route=levels[0]["approver_level"],
                            rules_applied=["Privileged access goes to exception review"],
                            **{**common, "evidence": evidence + [levels[0]["_source"]]})

    rules = ["Role eligibility"]
    if not eligible:
        return build_result("Recommend rejection", f"Role '{employee['role']}' is not eligible for {asset['item']}.",
                            rules_applied=rules, **common)
    rules.append("Availability")
    if not check_asset_availability(asset["available_qty"]):
        return build_result("Needs clarification",
                            f"{asset['item']} is not available now. Choose another item or wait for procurement.",
                            rules_applied=rules, **common)
    rules.append("Approval limit")
    if level is None:
        return build_result("Exception review", f"Cost INR {cost:,} is above every approval limit.",
                            route=f"Exception review ({levels[-1]['approver_level']})", rules_applied=rules, **common)
    common["evidence"] = evidence + [level["_source"]]
    rules.append("Department budget")
    if cost > budget["available_budget"]:
        short = cost - budget["available_budget"]
        return build_result("Exception review", f"Cost is INR {short:,} more than the department budget.",
                            route=f"Exception review ({level['approver_level']})", rules_applied=rules, **common)
    return build_result("Recommend approval", "All checked requirements are met.",
                        route=level["approver_level"], rules_applied=rules, **common)
