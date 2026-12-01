---
name: project-bootstrap
description: Initialize CES memory and discover a project-specific validation adapter.
---

# Bootstrap

Delegate to project_bootstrap. Read project docs and manifests, determine existing build/test/run commands and real project acceptance tests. Write `.ces/state/validation.json` as JSON: `cwd` (relative to worktree), `maker_checks` (array of argv arrays), `validator` (one argv array that returns exit code 0 for success). Example only (for a project that actually uses npm; on Windows use a verified executable path or an explicit native PowerShell command with fixed reviewed arguments): `{"cwd":".","maker_checks":[["npm","test"]],"validator":["npm","test"]}`. The validator is a project-provided deterministic command or script; it receives CES_ISSUE, CES_CRITERION and CES_WORKTREE environment variables. The project may have multiple languages. Do not impose any stack. If no suitable validator exists, mark pending and delegate creation when requested; empty command never passes. Document how acceptance criteria are checked, not just a build. Keep commands version-appropriate; do not guess. A new project can start without app code; a git commit is required before worktree use. Establish initial project-specific knowledge in Wiki and CURRENT; no unrelated edits. Check Mnemosyne availability using MCP or `python -X utf8 .ces/tools/memory.py stats`; tell Operator about failures. Do not copy raw secrets, configuration credentials or whole source into memory. Once ready replace Bootstrap pending with actual project status.

Confirm executable availability on native Windows. Use UTF-8, explicit argv and working directory; avoid implicit shell expansion and do not assume Bash. For application tools distributed as scripts, specify the real interpreter executable and script arguments.

Read `.ces/project.json` and inspect `application_root` (app/) only for application structure, manifests and tests. Git status, origin and base commit refer to app Git. Validation cwd remains relative to the app worktree root, not CES or app/ nested inside worktree. On migration or import rerun bootstrap; remove `layout_pending` from validation configuration only after commands are verified for the app layout (otherwise retain fail-closed state). Use Operational Mode without Task Reviewer. Keep CES state outside app.


## Binary policy

Confirm app/bin/ and the effective /bin/ app ignore rule using binary_policy helper through Git Manager; report tracked/ambiguous bin as a blocker. Discover native build commands and configure final compiled outputs to worktree-relative bin/ when supported, preserving intermediate native build directories. Do not edit tracked application build settings during bootstrap; delegate needed changes through Engineering Mode. Record exact build/output locations and commands in project knowledge. If no code/commands exist, keep validation pending. Ensure ignore rule is in authorized app base commit before LE.
