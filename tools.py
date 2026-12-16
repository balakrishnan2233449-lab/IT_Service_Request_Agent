"""LangChain tools: safe, read-only wrappers. There is deliberately NO save or approve tool."""
from langchain_core.tools import tool

from . import decision, lookups, retrieval


@tool
def get_employee_details(employee_id: str) -> dict:
    """Get an employee's department, role and grade by employee ID."""
    return lookups.find_employee(employee_id) or {"error": "Employee not found."}


@tool
def validate_request(employee_id: str = "", item: str = "", justification: str = "",
                     duration_months: str = "") -> dict:
    """List missing fields and invalid values in a service request."""
    return decision.validate_request(employee_id, item, justification, duration_months)


@tool
def check_employee_eligibility(employee_id: str, item: str) -> dict:
    """Check whether the employee's role may request this item."""
    employee, asset = lookups.find_employee(employee_id), lookups.find_asset(item)
    if not employee or not asset:
        return {"error": "Employee or item not found."}
    return {"role": employee["role"],
            "eligible": decision.check_employee_eligibility(employee["role"], asset["eligible_roles"])}


@tool
def check_asset_availability(item: str) -> dict:
    """Get the cost, type and available quantity of an item."""
    asset = lookups.find_asset(item)
    if not asset:
        return {"error": "Item not found."}
    return {**asset, "available": decision.check_asset_availability(asset["available_qty"])}


@tool
def get_approval_route(item: str) -> dict:
    """Get the approver level for an item from the approval matrix. It does not approve anything."""
    asset = lookups.find_asset(item)
    if not asset:
        return {"error": "Item not found."}
    levels = lookups.approval_levels(asset["request_type"])
    level = decision.get_approval_route(asset["unit_cost"], levels)
    if asset["request_type"] == "Privileged access" and levels:
        level = levels[0]
    return {"approver_level": level["approver_level"] if level else "Exception review"}


@tool
def search_it_policy(query: str) -> dict:
    """Search the IT policy and grade each section as Relevant or Partly relevant."""
    return retrieval.search_policy(query)


ALL_TOOLS = [get_employee_details, validate_request, check_employee_eligibility,
             check_asset_availability, get_approval_route, search_it_policy]
