---
name: task-decomposition
description: Turn an objective into the smallest independently executable and verifiable tasks before dispatch.
---
# Atomic task decomposition

Operator delegates planning to `task_engineer`, not to Maker. Supply the original user objective, explicit constraints, canonical project root and relevant memory references. Preserve the user's words and distinguish evidence from requirements. The engineer inspects the actual project and memory; no implementation, issue publication or validator changes during planning.

1. Identify the requested outcome, existing behavior, dependencies and applicable policies. Confirm paths, symbols, commands and assumptions against current sources. Record source references and base revision (or explicitly state that no commit exists).
2. Split into the smallest coherent changes that independently produce a testable result. Keep prerequisites, required tests and implementation of a single behavior together when splitting would leave an invalid intermediate state. Do not prescribe a line count or split merely to meet an arbitrary size target.
3. For each task use `task-specification` and `.ces/templates/task.md`. Give one concrete objective, scope, steps and expected results. If discovery is needed, create a separate read-only research task with explicit questions and evidence deliverables; do not guess.
4. Store drafts in the canonical root `.ces/state/task-drafts/` (create it if absent). Give each draft a stable safe ID and explicit dependencies. Return paths and short status to the caller, not full specs to Operator.
5. The caller delegates an independent `task_reviewer` with draft path, original objective and sources, not the author's self-assessment. Revise rejected drafts through `task_engineer` and obtain a fresh review of the revised version. If a material decision cannot be derived from evidence or authorized defaults, return a precise blocker to Operator. Do not loop indefinitely.
6. Only approved tasks with satisfied prerequisites are published by the coordinating role to the original queue: live GitHub issue with label `loop-demo` or demo fixture object (`key`, `summary`, `description`, `acceptance_criterion`). Copy the complete approved spec into issue body/description and exact acceptance criteria into the criterion field (live: clearly labeled Acceptance Criteria section). Hold dependent tasks as drafts until prerequisites are met; publish in dependency order. Do not publish a changed spec without fresh review. For infrastructure assignments, dispatch the approved contract directly to the named specialist rather than creating an application issue.

Existing LE discovery, ordering, PASS/FAIL and Act remain unchanged. Review is upstream preparation, not a new loop stage. Do not automatically retag or rewrite pre-existing issues. External manual queue edits can bypass this workflow; report that limitation rather than claiming enforcement.
