---
name: task-review
description: Independently assess a draft task for readiness and ambiguity before queue publication or dispatch.
---
# Definition of Ready

Read the draft, original user objective, project facts and referenced sources independently; do not rely on the author's verdict. Do not implement, edit the draft or run the application Checker. Check:

- One small coherent objective, no unrelated work, executable without previous chat.
- All template fields meaningful or explicitly inapplicable; no unresolved placeholders or conflicting requirements.
- Current state, paths, commands, prerequisites and source revision verified or explicitly framed as planned/research inputs; dependencies named and dispatch conditions explicit.
- Allowed and forbidden scope, exact inputs/outputs, permitted choices, ordered steps and applicable edge cases are clear enough for an inexperienced intern.
- Acceptance criteria numbered, observable, mapped to exact validation actions and expected results. Application criteria are supported by the configured validator or an explicit prerequisite task.
- Deliverables and report format are specified; no new permissions, unrelated refactors, invented facts or implicit product decisions.

Return READY only if all applicable items pass. Return REVISE with specific missing/conflicting sections and proposed clarification, or BLOCKED with the precise decision/evidence needed. A READY review with pending dependencies permits holding the draft, not publishing or dispatching it. Record verdict, draft reference and SHA-256 of exact reviewed file, source revision and findings in an adjacent `<id>.review.md` file. Caller compares the current draft digest with the review and obtains new review after any substantive edit. Never mark implementation PASS/FAIL; that remains the original Checker or relevant infrastructure verification. No guarantee of perfect LLM judgment; this is an independent review instruction, not a security gate.

Also check workspace, Git and artifact policy: the contract identifies owned paths, separates tracked changes from disposable data, specifies local task commit or N/A, and identifies required retained outputs. Reject blanket cleanup or unrelated source copies.
Verify the explicit CES root, app Git root and intended Git repository/paths. Standard Operational Mode procedures do not enter this review workflow.
