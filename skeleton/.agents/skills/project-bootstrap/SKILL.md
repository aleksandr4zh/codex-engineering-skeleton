---
name: project-bootstrap
description: Initialize CES memory and discover a project-specific validation adapter.
---

# Bootstrap

Delegate to project_bootstrap. Read project docs and manifests, determine existing build/test/run commands and real project acceptance tests. Write `.ces/state/validation.json` as JSON: `cwd` (relative to worktree), `maker_checks` (array of argv arrays), `validator` (one argv array that returns exit code 0 for success). Example only (for a project that actually uses npm; on Windows use a verified executable path or an explicit native PowerShell command with fixed reviewed arguments): `{"cwd":".","maker_checks":[["npm","test"]],"validator":["npm","test"]}`. The validator is a project-provided deterministic command or script; it receives CES_ISSUE, CES_CRITERION and CES_WORKTREE environment variables. The project may have multiple languages. Do not impose any stack. If no suitable validator exists, mark pending and delegate creation when requested; empty command never passes. Document how acceptance criteria are checked, not just a build. Keep commands version-appropriate; do not guess. A new project can start without app code; a git commit is required before worktree use. Establish initial project-specific knowledge in Wiki and CURRENT; no unrelated edits. Check Mnemosyne availability using MCP or `python -X utf8 .ces/tools/memory.py stats`; tell Operator about failures. Do not copy raw secrets, configuration credentials or whole source into memory. Once ready replace Bootstrap pending with actual project status.

Confirm executable availability on native Windows. Use UTF-8, explicit argv and working directory; avoid implicit shell expansion and do not assume Bash. For application tools distributed as scripts, specify the real interpreter executable and script arguments.
