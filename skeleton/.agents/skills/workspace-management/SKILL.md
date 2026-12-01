---
name: workspace-management
description: Keep all project work in one canonical root and isolated task worktrees.
---

# Project workspace

- Resolve the canonical CES root and `application_root` (app/) from `.ces/project.json`. The app has an independent Git repository; root Git tracks infrastructure only and ignores app/. Pass that root and the exact assigned worktree to every role. Never infer a different project from a current shell directory. Worktrees for LE remain under `.ces/worktrees/<issue-key>` as defined by loop-engineering; do not make a neighboring clone or a duplicate source tree for experiments.
- Keep the existing application layout. Write source only at contract-authorized paths in the assigned worktree; the Operator and infrastructure specialists do not edit application code. Do not create `_old`, `_new`, `_fixed`, `_backup`, `_v2` or timestamped source copies as version history. Intentional product variants or fixtures explicitly required by the task are allowed; use Git for revisions.
- Put CES-generated disposable files in `.ces/artifacts/temporary/<task-id>/`, evidence and deliverables in their respective task directories. Ordinary app-native build/cache directories inside the assigned worktree may stay where required by existing tooling. Do not redirect system/package-manager caches or change application layout without a separate approved task. External managed global skills/MCP are the already-authorized ownership exception, not an application workspace.
- Before writing, verify root, role, paths, git status and existing user changes. No symlink traversal outside the assigned root, no writing to another project's tree. Do not use blanket deletion, `git clean`, or recursive sweeps of source or unknown directories. Workspace Manager can diagnose stale worktrees and propose reviewed cleanup; the original LE Orchestrator alone performs its normal worktree removal. Preserve unowned files and active tasks.

Windows native only: use PowerShell literal paths and Git for Windows. Refuse traversal through NTFS junctions/reparse points, device names and paths outside the canonical project. Do not use Linux shell commands, WSL or Docker for CES operations.

For initial import use project-import SOP directly, not atomic task preparation. Never copy app files into CES root. Preserve the existing app structure and Git metadata during in-place migration. Do not run CES installer inside app/.


## Binary policy

Reserve app/bin/ for generated final binaries; never put source, permanent resources or nested Git repositories there. Verify the app root is the only source Git; separate root CES Git ignores /app/. Build in assigned worktree/bin/, not primary app/bin. Tool-required intermediate build directories can stay native but must not be staged. Use binary_policy helper for the canonical app only; no source changes or deletion of conflicting bin contents.
