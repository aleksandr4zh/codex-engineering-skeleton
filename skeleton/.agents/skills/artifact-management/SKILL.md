---
name: artifact-management
description: Allocate task-local artifact directories and remove only owned disposable data after completion.
---

# Artifact lifecycle

Use canonical root, never the worktree as CES storage root. From that root run:

```powershell
python -X utf8 .ces/tools/artifacts.py prepare TASK_ID
python -X utf8 .ces/tools/artifacts.py cleanup TASK_ID --finished
```

`prepare` allocates task directories for temporary files, evidence and deliverables and marks ownership of the temporary directory. Repeated prepare for the same active task is allowed; do not reuse IDs for unrelated tasks. The helper does not adopt an unmarked temporary directory. Use exact safe task ID (ASCII letters/digits, underscore or hyphen). Keep only disposable task-owned content in temporary; never put application files, user data, memory or the only copy of required output there. Write required test logs, evidence and current deliverables directly to their respective task directories; record references in the task report and durable memory. All artifact directories are local and Git-ignored; tracked application deliverables belong at their assigned application paths. Do not commit logs or secrets. Preserve evidence subject to the original LE policy; do not preserve failed worktree/branch contrary to LE.

After an LE cycle completes (PASS or FAIL and Act cleanup) or a non-LE task reaches a terminal state, Operator delegates a fixed routine cleanup assignment to Artifact Manager, with exact task ID, status and confirmation all writers have stopped. This is separate from original LE, never a new validation gate or retry. Before cleanup ensure the required output/evidence was saved outside temporary, all agents and child processes have stopped, no linked task worktree remains, and no retained output refers to temporary. The --finished flag is the caller's explicit confirmation, not a detected task state. `cleanup` removes only the owned temporary task directory, refuses symlinks, tracked files or a remaining task worktree, and is idempotent when absent. Never use cleanup on an active task. Report cleanup success/no-op/blocker; do not alter original result if cleanup fails.

Do not sweep all directories by age, use `git clean`, or delete evidence/deliverables, sources, memory, other tasks, existing unmanaged files or native build directories in the primary checkout. Native temporary builds inside an LE worktree disappear when that worktree is removed. Superseded retained deliverables or evidence can be deleted only in a separate reviewed retention task that names exact owned paths, verifies no current reference/dependency, and preserves required records. Report stale artifacts of unknown ownership instead of removing them. No automatic retention period is assumed.


## Binary policy

Canonical app/bin/ is for current generated final binaries, separate from CES task artifacts. Use worktree/bin/ for task builds; preserve requested candidate output in owned deliverables before worktree removal with source revision and task ID. Never publish FAIL output. When authorized and after PASS, publish/replace the exact owned validated result in app/bin/ and record its revision, hash and path. Stop writers and verify no tracked or user-owned files, no links/junctions, and no active references before removing superseded owned binaries. No age-based sweep or deletion of unknown bin contents. This is separate from original LE, not a new verdict gate.
