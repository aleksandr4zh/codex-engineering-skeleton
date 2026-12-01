---
name: strict-task-execution
description: Execute only the explicit atomic assignment without guessing, unrelated changes or scope creep.
---
# Strict execution

Read the assigned contract, role instructions and required sources. Confirm target root/worktree, required inputs, prerequisites and allowed scope before making changes. Execute the specified steps only; choose among options only where expressly delegated. Do not perform unrelated refactoring, fixes, dependency upgrades or design changes. Do not weaken tests, change acceptance criteria, expand permissions or silently substitute an alternative result. If reality differs materially from the contract, prerequisites are missing or instructions conflict, stop the affected work and return a precise blocker; do not invent requirements. Report incidental findings as separate task proposals.

Validate as assigned, record actual results and references, and use `.ces/templates/task-report.md`. Keep long evidence outside Operator context. A successful report is not an independent verdict. Maker follows the original LE role: run maker checks, commit assigned changes, no checker validator or PR. Checker follows only the original independent assignment and deterministic validator, no extra checks or edits. For an already-running LE cycle with incomplete input, report the operational blocker to Orchestrator; it applies the existing cycle semantics, not an invented retry or gate.

When delegating a new discretionary task, use task-decomposition/specification and independent task-review before dispatch. The existing predefined LE role assignments and routine explicitly specified lifecycle/bootstrap/memory operations may use their fixed role contract without recursive planning/review; pass concrete inputs, allowed scope, expected outcome and completion report. This avoids infinite delegation and preserves automatic persistence. Novel changes to those workflows require normal task preparation. No role prompt is a technical permission boundary.

Apply workspace-management, git-management and artifact-management to every assignment. Use the canonical root and exact assigned paths; never create source-copy backups. For application modifications commit assigned changes locally before original Checker. Allocate task-local artifacts if needed; retain required evidence/deliverables, report disposable path and whether all writers stopped. No blanket cleanup or staging. Routine post-task cleanup is delegated to Artifact Manager outside LE; its result is not the Checker verdict.

For routine operations identified by operation-routing, use the fixed operational-execution SOP with explicit input, scope and checks. No independent task review for standard import, install/migration, bootstrap, initial commit, routine memory or artifact operations. Novel work continues through atomic task preparation; never change LE itself.


## Binary policy

For build-related assignments specify the exact working directory, output bin/ location, authorized generated files, whether local publication is required, and exact cleanup conditions. Do not commit generated binaries or perform unrequested build configuration changes.
