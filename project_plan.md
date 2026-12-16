# IT Service Request Approval Decision Support Agent — Project Plan

**Project type:** Advisory / decision support  
**Status:** Planning draft based only on the supplied project guide.  
**Safety boundary:** The agent recommends and records pending requests; a human approver makes every final decision. It never grants access.

## 1. Intended user
IT service requesters, IT support staff, and human approvers who need to review service requests. **Exact user roles: To be confirmed.**

## 2. Problem
Requests can be incomplete or hard to compare. Reviewers need to check employee eligibility, asset availability, budget, cost limits, and the correct approval route consistently.

## 3. Decision to support
The agent helps a human decide whether a request appears complete and which outcome or route to consider: **recommend approval, reject, ask for clarification, or send for exception review**. The human approver alone decides whether to approve. The agent does not grant access or claim a request is approved.

## 4. Expected benefit
Organise request details, point out missing information, compare available evidence with stated limits, and show a traceable recommendation and route.

## 5. Inputs and outputs
**User provides:** employee ID; requested item or access; job-related justification; duration when applicable; and estimated cost if not already in the records. The exact required fields and cost source are **To be confirmed**.

**Agent returns:** completeness results; employee and asset/budget checks; applicable approval route; recommendation (or why it cannot recommend); source references; missing information; limitations; and a clear human-review reminder. A saved record stays **Pending** and receives a unique request ID. Saving is duplicate-safe and never means approval.

## 6. Information, rules, and actions
- **Needed information:** requests, employees, assets, budgets, approval matrix, and IT policies.
- **Rules stated in the guide:** validate completeness and role eligibility; check availability and budget/cost limits; identify an approval route; privileged access goes to exception review; blank justification needs clarification; a duplicate pending request is not saved again; recommendations are not approvals.
- **Sources:** `requests.csv`, `employees.csv`, `assets.csv`, an XLSX workbook for budgets and the approval matrix, and an IT-policy PDF. The supplied archive contains student-shortlisting examples, not these sources.
- **Actions:** validate, look up, compare, calculate only from confirmed values, route, explain, and (after duplicate checks) save a pending request.
- **Not supplied:** approved employee-role eligibility criteria, budget values/periods, asset inventory, detailed cost bands, software route, duplicate matching definition, and the approved policy. These remain **To be confirmed**.

## 7. Simple workflow
**Request → check required fields → ask for missing or unclear details → retrieve employee, asset, budget, matrix, and policy evidence → check evidence relevance → compare only confirmed rules and values → choose a route → recommend or explain why no recommendation is supported → human review → save as Pending only when permitted.**

If sources conflict, evidence is insufficient, or no suitable route exists, stop and say what needs confirmation. Do not guess or silently fill gaps.

## 8. Agent boundaries
- Must not approve a request, grant access, or perform the requested IT change.
- Must not invent employee facts, evidence, policy rules, limits, or source references.
- Must not treat a recommendation or pending record as an approval.
- Must not save an incomplete or duplicate request as a new pending record.
- Must show uncertainty and route consequential choices to a human.

## To be confirmed
1. Which staff roles may submit, review, and approve each request type?
2. What exact eligibility rules apply to each employee role and request type?
3. What is the approved budget period, and how are commitments and remaining funds calculated?
4. What cost bands and approver levels apply to hardware, software, and other items?
5. How should duplicate requests be matched, and which statuses count as pending?
6. Which durations are required, and what durations are allowed?
7. What approved policy, employee, asset, and budget records should be used?
8. Who is the human approver for exception review, and what evidence must be retained?
