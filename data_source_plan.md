# IT Service Request Agent — Data-Source Plan

**Status key:** Missing = not included in the supplied materials. Demo created = synthetic example only, not a real or approved source. To be confirmed = a trainer or policy owner must decide.

| Information, document, or rule needed | Why the agent needs it | Likely format | Status | What to do next |
|---|---|---|---|---|
| Service requests: ID, employee, item/access, reason, duration, cost, status | Check completeness and duplicate pending requests | CSV | Missing; synthetic demo created | Replace demo rows only with approved, privacy-safe sample data |
| Employee ID, department, role, grade | Check employee role eligibility | CSV | Missing; synthetic demo created | Ask trainer for approved employee fields and eligibility rules |
| Asset inventory and availability | Check whether requested equipment/software is available | CSV | Missing; synthetic demo created | Ask for the approved inventory source and availability meaning |
| Department budgets and commitments | Compare a request cost with remaining funds | XLSX | Missing; synthetic demo created | Ask trainer for budget period, currency, and calculation method |
| Approval matrix by request type and cost | Identify the approval route and limits | XLSX | Partial example only: guide shows Hardware 50,000 to Manager and Hardware 200,000 to Director; these are not confirmed as approved rules | Ask whether the rows are examples or approved bands, and how boundaries/over-limit requests work |
| IT policies for software, hardware, privileged access, procurement | Retrieve relevant rules and explain evidence | PDF | Missing; fictional demonstration PDF created, not an approved policy | Request the actual approved policy before real use |
| Role-based eligibility rules | Decide whether an employee/request combination is eligible | Policy or approved matrix | Missing | Ask for role/request criteria, evidence, and exception handling |
| Budget calculation and period | Check whether sufficient funds remain | XLSX or approved finance source | To be confirmed | Confirm period, currency, committed-spend treatment, and formula |
| Duplicate definition and statuses considered pending | Avoid creating a second active request | Approved procedure | To be confirmed | Confirm matching fields and which statuses count as pending |
| Privileged-access handling | Route sensitive access requests safely | Policy | Guide states exception review; detailed criteria are missing | Confirm required evidence, approver, duration, and review process |
| Required fields and duration rules | Detect incomplete requests | Approved form/policy | Partial: guide names employee ID, item/access, justification, and duration where applicable | Confirm when duration is required and valid values |
| Save, ID, timestamp, and idempotency rules | Keep pending requests traceable and duplicate-safe | Approved procedure | Concept stated; exact ID format and retention are missing | Confirm how IDs are issued, save eligibility, and retention period |

## Questions for the trainer
- Which real, approved files should replace each synthetic example?
- Are the hardware cost rows approved limits or merely illustrative examples?
- What are the exact eligibility, budget, asset-availability, and duplicate rules?
- Which additional request types and approval routes are in scope?
- Who owns exception review and final approval?
- What personal data may be retained, and for how long?
