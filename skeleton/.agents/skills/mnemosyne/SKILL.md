---
name: mnemosyne
description: Use local Mnemosyne memory and the upstream installation skill for durable project context.
---

# Mnemosyne

Upstream skill: https://github.com/eugeneproai/skills/tree/main/mnemosyne (MIT, Eugene Pro). Use its installation process; the project-specific adapter here additionally fixes a shared data directory. Install the upstream skill if desired by `npx skills add https://github.com/eugeneproai/skills/ --skill mnemosyne` in the chosen scope; do not overwrite an existing external global skill. Review it before execution. Check `uv` availability; install runtime with `uv tool install "mnemosyne-memory[mcp]"` or `python -m pip install "mnemosyne-memory[mcp]"` in a dedicated environment. Runtime installation is distinct from project Full Replace. No global Codex config changes needed. Ensure `mnemosyne` is on PATH. If installed after CES, reopen Codex; if PATH differs update project `.codex/config.toml` command to the absolute executable.

Tools: `mnemosyne_remember` (concise durable memory), `mnemosyne_recall` (relevant context), `mnemosyne_forget` (known stale record), `mnemosyne_stats`, `mnemosyne_sleep` (occasional consolidation when available). Use MCP schemas actually advertised, never guess parameters. For CLI fallback use `python3 .ces/tools/memory.py store "fact" "source" 0.9` and `python3 .ces/tools/memory.py recall "query" 3 --json`. Use same canonical data directory across worktrees; keep remote models and sync off unless explicitly configured. Avoid complete conversations and secrets; mark unverified reports and link to Wiki. Do not store data in global default memory. If memory service unavailable, report and keep receipt pending. See https://github.com/mnemosyne-oss/mnemosyne/blob/main/docs/integrations/codex-mcp.md.
