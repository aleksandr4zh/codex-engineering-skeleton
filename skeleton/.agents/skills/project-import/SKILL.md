---
name: project-import
description: Import existing application files into the independent app repository without engineering-loop overhead.
---

# Project import SOP (Operational Mode)

Input: explicitly identified canonical source folder, CES root, app root from `.ces/project.json`, whether preserve external Git history (default no), authorization to copy. Never copy into CES root or modify the source. Never copy parent source into itself; reject overlapping paths, links/junctions/reparse points, inaccessible files, destination collisions or an existing nonempty app without a reviewed import scope. The empty Git directory created by CES is allowed. Preserve original application layout and hidden files such as `.github`, `.gitignore`, `.gitattributes`; do not import external AI configuration (`AGENTS.md`, `AGENTS.override.md`, `.codex`, `.agents/skills`) or CES metadata. Never copy `.git` by default; if history preservation requested, use a separately authorized Git-aware migration, not an overlay. A source folder already being installed in-place is handled by installer migration, not copy import.

Workspace Manager enumerates files once, derives exact include/exclude manifest using existing project ignore rules plus verified secret/cache/build paths (do not exclude source just by guessed names). Inspect for credentials, private keys, local env files, sensitive configuration; do not read secrets into chat/memory. If unsure, exclude and report or request decision if necessary. Record manifest and hashes in owned local evidence; no file-list dump to Operator. Copy selected files preserving relative paths under app, no overwrite; verify counts, paths, hashes and source unchanged. If copy fails stop and report partial paths; do not sweep unrelated files. No task review loop for this SOP.

Then delegate Project Bootstrap to inspect app, configure validation relative to app/worktree and update current knowledge; Memory Keeper/Knowledge Manager persist facts; Git Manager checks staged paths and makes initial local app commit only if authorized (no secrets/cache/ignored files; no blanket add). Do not alter app source during import. Artifact Manager removes owned disposable files after terminal completion. Report included/excluded counts, conflicts, application Git status, commit hash or blocker, validation readiness. No automatic push.
