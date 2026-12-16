"""Day 3: find one record in the project files."""
from .data_loader import BASE, KNOWLEDGE, DataError, read_csv, read_xlsx

SAVED_FILE = BASE / "app_data" / "saved_requests.csv"


def _same(a, b):
    return str(a or "").strip().casefold() == str(b or "").strip().casefold()


def _find_one(rows, key, value, source):
    """Return the single matching record, None if not found, DataError if records conflict."""
    matches = [row for row in rows if _same(row.get(key), value)]
    if len(matches) > 1:
        raise DataError(f"Conflicting records for '{value}' in {source}.")
    return matches[0] if matches else None


def _number(value, field, source):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise DataError(f"'{field}' is not a number in {source}.")
    if number < 0:
        raise DataError(f"'{field}' cannot be negative in {source}.")
    return int(number)


def find_employee(employee_id):
    employee = _find_one(read_csv(KNOWLEDGE / "employees.csv"), "employee_id", employee_id, "employees.csv")
    if employee:
        employee["_source"] = f"employees.csv, record {employee['employee_id']}"
    return employee


def list_items():
    return [row["item"] for row in read_csv(KNOWLEDGE / "assets.csv")]


def find_asset(item):
    asset = _find_one(read_csv(KNOWLEDGE / "assets.csv"), "item", item, "assets.csv")
    if asset:
        asset["unit_cost"] = _number(asset["unit_cost"], "unit_cost", "assets.csv")
        asset["available_qty"] = _number(asset["available_qty"], "available_qty", "assets.csv")
        asset["_source"] = f"assets.csv, record {asset['item']}"
    return asset


def find_budget(department):
    budget = _find_one(read_xlsx("budgets.xlsx"), "department", department, "budgets.xlsx")
    if budget:
        budget["available_budget"] = _number(budget["available_budget"], "available_budget", "budgets.xlsx")
    return budget


def approval_levels(request_type):
    """All approval limits for one request type, smallest first."""
    rows = [r for r in read_xlsx("approval_matrix.xlsx") if _same(r["request_type"], request_type)]
    for row in rows:
        row["max_cost"] = _number(row["max_cost"], "max_cost", "approval_matrix.xlsx")
    return sorted(rows, key=lambda r: r["max_cost"])


def pending_requests():
    """Requests from the demo file (all treated as pending) plus requests saved by the app."""
    rows = read_csv(KNOWLEDGE / "requests.csv")
    for row in rows:
        row["_source"] = f"requests.csv, record {row['request_id']}"
    if SAVED_FILE.exists():
        for row in read_csv(SAVED_FILE):
            if row["status"] == "Pending":
                row["_source"] = f"saved_requests.csv, record {row['request_id']}"
                rows.append(row)
    return rows


def find_duplicate(employee_id, item):
    for row in pending_requests():
        if _same(row["employee_id"], employee_id) and _same(row["item"], item):
            return row
    return None
