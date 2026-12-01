# Instructions for AI agents using the CES distribution

This is the **distribution repository**, not an installed application project. Read README.md and docs/ARCHITECTURE.md before acting. The target project's operating instructions are in `skeleton/AGENTS.md`. Do not treat the distribution as the installation target.

## Install into a user-selected project

1. Resolve the explicit target root; never infer global HOME/CODEX_HOME or another repository as the target. Require native Windows PowerShell, Python 3.11+ on PATH, Git for Windows, local Codex and available Mnemosyne. No WSL, Docker or Bash. Refuse non-Windows installation; use the native Windows sandbox. Run `python -X utf8 install.py --target <canonical-target>` (dry-run). The user must authorize the Full Replace for this specific target; then use `--apply --install-memory` and optionally `--github` if live requested. No backups, no merges of legacy agent config. Preserve application source and tests, Git history, unrelated projects and all pre-existing global resources. Do not follow symlinks outside the target.
2. Use the generated project config and hooks. Do not modify global config as a side effect. Existing runtime may be reused. Install a missing dependency locally; if user authorizes global additions, use the managed-resources workflow and record ownership. Never delete or overwrite external global components.
3. Open a fresh Codex session in the target after trust/permissions are approved. Delegate bootstrap to `project_bootstrap`. Do not assume successful hook execution or tool availability. Ask the relevant specialist to verify actual results. Do not require user to copy old context. Never place tokens in the repository.
4. For development, main Codex acts as Operator, not developer. Delegate engineering tasks through Orchestrator, Maker, independent Checker; infrastructure tasks to named specialists. Do not add retry gates, new failure semantics, automatic merge or change original LE behavior without explicit user direction. Keep memory outside chat history; use project-local Mnemosyne plus OKF Wiki. Use concise reports. Do not install Cognee or hardware-specific policies.
5. Run `python -X utf8 -m unittest discover -s tests -v` in the distribution to verify changes to the installer/hooks. For real integration acceptance use docs/TESTING.md. Distinguish verified behavior from assumptions. Do not claim that compaction is disabled, that root/child permission isolation is enforced by role prompts, or that external actions succeeded without evidence.

## Maintenance

Keep skeleton generic: no application stack, source layout, preconfigured product or domain agent. Infrastructure specialists are allowed and encouraged. Keep configuration native to Codex; auxiliary scripts only where needed. Do not overwrite pre-existing project files outside Full Replace scope. Do not store full chats/logs in memory; use structured facts and source refs. Preserve existing CES data on reinstall; global ownership records are not backups. Update README, version and tests together when changing behavior. Do not publish or create remote repos without authorization.

## Atomic Task Engineering (v0.2.0)

When maintaining CES, use the same atomic task principles: one small independently verifiable outcome, checked facts, exact scope/steps and acceptance checks, independent specification review before dispatch. See `skeleton/.agents/skills/task-decomposition/`, `task-specification/`, `task-review/` and `strict-task-execution/`. Do not change original LE discovery, Maker/Checker order, validator verdict or Act semantics; preparation happens before publication. Preserve application source permissions and the project/global installation boundary. Templates in `skeleton/.ces/templates/` must be deployed on install/reinstall.

## Workspace and artifact management (v0.3.0)

Installed projects follow workspace-management, git-management and artifact-management skills. All application changes are delegated, task commits are local before independent verification, and task temporary artifacts are removed only by the owned-directory helper after confirmed terminal completion. Do not change original LE semantics. Preserve existing project artifacts, memory, state and user files during reinstall; no retention sweep in the installer. Global resource ownership policy is unchanged. Check new safety tests and report native Codex behavior separately from deterministic helper tests.

## Windows Native (v0.4.0)

Use PowerShell, native `.exe` binaries and UTF-8. Resolve paths with `Resolve-Path -LiteralPath`; never use Unix shell syntax or WSL as fallback. Reject NTFS junctions/reparse points in managed paths before replacement or deletion. Preserve existing project data and global ownership. Test on a real Windows host or the Windows Actions workflow; portable helper tests do not establish native integration. Follow README for Mnemosyne and hook acceptance.

## v0.5.0 — separate application repository and operational SOPs

Read `docs/INSTALLATION.md`. Install only into the explicit CES root (never app/). First installation into an existing project relocates the entire original app including `.git`, `.github` and Git config to app/; legacy AI config selected by Full Replace is removed. Dry-run prints moves and replacements; authorize this migration before apply. Existing CES v0.4 root Git becomes app Git (including its original history); the new root Git tracks CES only. Do not move an ambiguous existing app/, active linked worktree, submodule or reparse path. Updates in split layout do not touch app. Standard installation, initial import and bootstrap are Operational Mode; use fixed SOP, not task reviews. If local Git authentication fails, obtain the complete distribution from the authorized GitHub connector, a ZIP, or local folder; verify every file against one revision before applying. Do not pretend connector access automatically provides local Git credentials.

## Source and binary management (v0.5.1)

The application source Git is located exclusively at app/. Root Git is CES only and excludes /app/. Installer reserves app/bin/ for compiled output and appends /bin/ to app/.gitignore while preserving existing rules and index. Refuse tracked bin (HEAD or index), ambiguous existing contents or links; never delete or untrack user files to force installation. On split-layout updates this narrow binary policy is the only permitted app-side installer mutation. Preserve imported ignore rules; use binary_policy helper and commit the rule in app only with authorization before worktree builds. Build output is untracked; no forced staging of binaries. Preserve original LE semantics and use existing agents for build output management.
