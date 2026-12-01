---
name: git-management
description: Use local Git for precise atomic task commits without unrelated changes.
---

# Git lifecycle

For each assigned application code task Maker works in the exact LE worktree and commits the task's changes locally before independent Checker. Read `git status --short`, branch and base revision before editing. Review `git diff` and `git diff --cached` before committing; stage only the explicit paths in the approved task (including intended deletions). Do not use blanket `git add .` or `git add -A` in a shared tree. Do not stage user changes, credentials, local CES state, logs, artifacts or unrelated files. If a target file contains pre-existing unrelated changes that cannot be separated safely, report a blocker.

Use a task ID and clear outcome in the commit message, e.g. `TASK-42: implement configuration parsing`. Aim for one logical local commit per atomic modification task; read-only, no-change and ephemeral memory operations report N/A with reason. For tracked infrastructure configuration edits use the assigned specialist or Git Manager, explicit scope, and local commit if the contract authorizes it. Bootstrap may prepare a first base commit only from specifically authorized paths; never silently stage the entire existing project.

Report commit hash, branch, changed paths and check status. Git is source history, not duplicate backup source files. Do not amend/rebase/reset/force-push, automatically merge, delete unrelated branches or push outside authorized scope. Original LE semantics are unchanged: Maker commits, Checker independently validates, Act keeps successful branch and removes worktree (push/PR/issue close in live mode), failure removes its branch/worktree. Do not add a gate or change verdict. If Git operations fail, report the actual blocker rather than claiming success. Git Manager supports Git hygiene, not application editing or taking over LE Act.

Two independent repositories: use `git -C <application_root>` for app operations and `git -C <CES root>` for infrastructure; the latter must ignore app/ and never stage it. Verify the actual Git top-level before any commit, push or worktree action. Worktrees are registered with app Git. Existing Git history/remote/staged changes migrate unchanged except old AI config replacement; never create automatic migration commits in the original app repo or reset its index. Initial import/base commit uses the Operational Mode SOP, only explicitly authorized paths. No automatic push.
