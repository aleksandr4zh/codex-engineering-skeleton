---
name: managed-resources
description: Track ownership of global skills and MCP and manage project-scoped resources.
---

# Managed resources

Full Replace never touches global configuration. Global components may be installed or removed on request or as necessary within authorized permissions; existing global components are external. Use `python -X utf8 .ces/tools/resources.py` for registry-backed operations. `list` shows owned entries; `add-skill NAME SOURCE`, `add-mcp NAME -- COMMAND ARGS`, `remove skill NAME`, `remove mcp NAME` (see --help). The registry is shared across CES projects; it records ownership, project ID and fingerprints, not backups. Only add absent names; refuse changed or external resources. For shared resources register use with `claim KIND NAME` and release with `release KIND NAME`; removal refuses if another CES project has claimed it. Unregistered consumers cannot be detected automatically; check before removal. Do not treat an existing component as owned or modify unrelated global TOML. Do not put secrets into CLI arguments, memory, or registry. Project-scoped changes use `.codex/config.toml` and `.agents/skills/`; only responsible managers may change them. Review downloaded skills and servers before executing. No global deletion during install.

Windows registry lives in `%LOCALAPPDATA%/CES/managed-resources.json` (a previous registry, if present, is preserved). A lock file blocks concurrent mutation. If a stale lock remains after a crash, verify the recorded PID and absence of an active operation before a separate authorized removal. Native `codex.exe` is required for MCP; do not fall back to Bash/WSL.
