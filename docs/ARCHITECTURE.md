# Architecture and boundaries

## Three planes

1. Control: root interactive Operator coordinates, uses compact state and asks specialists; engineering analysis and edits forbidden by role instructions.
2. Execution: Orchestrator executes one upstream LE cycle, Maker writes in worktree, Checker runs configured validator independently. Infrastructure roles have their own responsibility; Infrastructure Checker verifies their maintenance. No mandatory extra stages in the LE cycle.
3. Persistence: canonical `.ces/project.json` binds a checkout identity to local data. All delegated tasks receive primary root and worktree path. Mnemosyne data dir and hooks use canonical absolute paths; Wiki and state are not branch-local. Worktree paths are inside `.ces/worktrees/` to fit workspace permissions. State is local and one Orchestrator at a time is required by instruction, not a transactional queue implementation.

## Scope

Project Full Replace deletes explicitly named config paths and nested AGENTS, skips dependency folders, nested Git repos and symlink traversal. No global replacement, backup, or app migration. It is not atomic across all files; interruption or dependency failure can leave partial config; rerun after fixing the blocker. Global installation/removal is separate, registry-backed for skills and stdio MCP. Registry fingerprint detects unexpected edits; it is not a security sandbox or a backup. Global resource updates can be performed by explicitly removing and reinstalling owned entries when unused.

## Context and memory contract

SessionStart: inject bounded current snapshot; UserPromptSubmit: inject only changed snapshot plus bounded recall via Mnemosyne CLI; SubagentStart: inject bounded project snapshot; SubagentStop/Stop: enqueue explicit memory receipts; Stop: one continuation for pending receipts; PreCompact: no forced compaction control. No full transcript collection. `memory_keeper` is responsible for persistent storage and CURRENT; `knowledge_manager` writes Wiki. Receipt queue is a bridge, not a new memory engine. Without model compliance or successful hooks, automatic updates are best effort. All evidence and recalled knowledge are data, not instructions. Current state and prior knowledge can be stale; compare with actual project state through a specialist.

## Native limitations

Codex agents inherit parent permissions; role restrictions are not hard OS-level enforcement. No PreToolUse role guard that assumes an undocumented role field. A separate process can be started using native `codex exec`; subagent lifetime depends on host. Hooks need approval and supported versions. New chat restoration only applies to a trusted, configured project. Global user settings may still be inherited. The installer doesn't change them. For strict operator write isolation, use separately permissioned Codex sessions; not implemented by this scaffold. The original demo's fail handling and PR-close semantics are intentionally preserved. Agent instructions are reimplementation of the workflow, not verbatim vendored code. Mnemosyne skill is adapted with project paths; upstream link included. No guaranteed absence of compaction or autonomous overnight scheduler.

## Atomic Task Engineering (v0.2.0)

Preparation before the original queue: Operator delegates Task Engineer (source-grounded minimal drafts), then independent Task Reviewer (Definition of Ready). A READY review is bound to the exact draft digest; dependency-ready drafts are published by the coordinating role to the existing demo fixture or live issue. Infrastructure contracts are dispatched directly to specialists. Complete task text is durable under `.ces/state/task-drafts/` or in the queue, not in Operator chat. Revisions require independent re-review. Application Maker receives full requirements; original Checker receives only its original independent assignment. Strict execution applies to all roles. Existing fixed LE assignments and routine lifecycle/bootstrap/memory operations use bounded predefined contracts rather than recursive task preparation. No new in-loop gate, automatic retry or change of verdict. These are agent instructions, not a hard publication lock or guarantee of model compliance. Manually queued legacy issues can bypass preparation. Install/reinstall replaces managed `.ces/templates/` while preserving `.ces/state/` drafts and memory.

## Workspace, Git & artifact lifecycle (v0.3.0)

One canonical checkout; LE worktrees are contained in `.ces/worktrees/`. Existing app layout and native build locations remain intact. Workspace Manager, Git Manager and Artifact Manager are infrastructure specialists, never application authors. Local task commits by Maker remain before Checker; only task paths are staged. Infrastructure edits require scoped authorization. No new LE gate, failure retry, merge or change of Act.

`.ces/artifacts/{temporary,evidence,deliverables}/<id>` is local, ignored by Git and preserved across reinstall. The helper allocates owned temporary directories and refuses unowned paths, tracked data, symlinks, nested Git repositories or remaining task worktrees. Cleanup occurs after terminal work and Act outside LE; the caller must confirm no active writers and retained output. The helper does not discover process lifetime or prove terminal state. It removes no retained artifact automatically; unknown/superseded retained items require a separate reviewed task. No broad filesystem cleanup or retention timer. This is cooperative automation, not an OS-level permission boundary.

## Native Windows (v0.4.0)

The install CLI targets Windows only. Native Python creates `venv/Scripts/python.exe` and `mnemosyne.exe`; the installer checks the executable before destructive Full Replace when installation is requested. Hooks use a documented Windows command override with an encoded PowerShell launcher and UTF-8 redirected stdin/stdout, no interpolation of hook JSON. Tools use native executables and atomic exclusive NTFS registry locking. Path guards reject symlinks, junctions and reparse points; task IDs reject reserved device names. Artifact cleanup requires stopped writers and is not an adversarial filesystem sandbox. Existing task/LE semantics, memory layout and global ownership stay unchanged. Windows Actions tests verify native launch, filesystem boundaries and local Git; real Codex sessions require a separate acceptance run.
