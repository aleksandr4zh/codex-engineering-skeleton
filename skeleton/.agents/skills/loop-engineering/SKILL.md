---
name: loop-engineering
description: Run one original le-demo cycle adapted to Codex and a project-specific validator.
---

# Loop Engineering

Reference: https://github.com/eugeneproai/le-demo/tree/main and https://ai4dev.ru/posts/loop-engineering-demo/. This is a new Codex adaptation, not a redistribution of upstream code. Preserve the original one-cycle behavior, including terminal Failures and closing issue when PR is created. No new retry, merge or validation gates.

Use primary checkout as project root. Read `.ces/state/loop-state.md` (Completed, Failures, In Progress), `.ces/state/validation.json`, and project knowledge. These are local canonical paths; do not copy state into worktrees. Explicitly serialize loop runs; do not run two Orchestrators for the same project. Modes: `demo` (local `.ces/fixtures/demo-issues.json`, no GitHub calls) and `live` (GitHub MCP, configured token). Default demo unless user requests live or project has explicitly selected live. Resolve repo owner/name from origin; base branch from project setting or confirmed remote default. Do not guess. Each task needs key, summary/title, description, acceptance_criterion. Do not use arbitrary untrusted issue key in shell commands; accept only digits for live and safe alphanumeric/hyphen/underscore for demo.

1. Discover: choose the first fixture issue, or oldest open issue labeled `loop-demo` from GitHub. Skip any key already in Completed, Failures, or In Progress. If none, record no new work under Completed and stop. Record active issue in In Progress. Do not automatically retry failed tasks.
2. Isolate: ensure a base commit exists, then `git worktree add -b fix/<key> <root>/.ces/worktrees/<key> <base>`; use one clean worktree per issue. The target application layout is unchanged.
3. Delegate: spawn a fresh `maker` with the complete issue data (including the full task specification if present; never reduce explicit requirements to a summary), worktree and canonical CES root. Wait for its report. Do not implement yourself. Maker runs configured checks and commits assigned changes (no PR or close).
4. Verify: spawn a fresh `checker` with issue key, criterion, worktree, root. Do not pass Maker report or assumptions. Wait for PASS/FAIL from the configured validator; do not add independent rules. If it cannot execute, report failure or operational blocker rather than inventing a verdict.
5. Act: on PASS in live mode push the feature branch, create PR into base (`[<key>] <title>`, body `Fixes #<key>`), then close the issue with PR reference. In demo record simulated PR and close. Record Completed, remove In Progress entry, remove worktree, keep branch. On FAIL record failure reason under Failures, remove In Progress entry, remove worktree and delete feature branch; do not create PR or close issue. Git requires removing worktree before deleting its checked-out branch. If worktree has uncommitted changes, original cleanup entails discarding only that issue worktree; never touch primary app checkout. If external tool or cleanup fails, report accurately and retain state for manual recovery; do not label successful actions that did not happen.

Send concise outcome and memory receipt to Operator. Memory processing is outside the original verdict/Act semantics, not a new gate. Do not auto-merge or deploy. Loop state is authoritative for processed issues. For repeat cycles, Operator can delegate a new Orchestrator; one issue per invocation.

Atomic task preparation (`task-decomposition`, `task-specification`, `task-review`) takes place before publishing into this queue. Do not add a review step or change discovery/verification/Act inside LE. Maker and Checker follow `strict-task-execution` within their original roles. For manually queued legacy issues, the original cycle is not changed; report material ambiguities through existing operational blocker handling rather than inventing requirements.
