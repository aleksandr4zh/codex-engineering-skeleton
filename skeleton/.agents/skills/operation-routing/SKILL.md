---
name: operation-routing
description: Choose the least costly safe workflow for each user objective.
---

# Route objectives

Operational Mode: use a fixed SOP and delegate directly to the owning specialist(s). Includes CES install/update/migration, initial source import, bootstrap, normal local Git initialization/initial commit, approved standard skill/MCP install/remove, memory recall/persistence and owned artifact cleanup. No Task Engineer, Task Reviewer or LE for these fixed operations. Give exact source/target paths, authorization, allowed scope, expected checks and report. Perform sequential dependent steps without requesting intermediate confirmations when already authorized. If an unknown collision, irreversible action, possible secret, missing permission or material decision cannot be resolved safely, report the specific blocker; do not guess. A failed operation does not authorize retries that could overwrite user data.

Engineering Mode: new functionality, bug fixes, refactoring, code changes and nonstandard infrastructure changes use atomic preparation + independent review; application engineering then uses original Loop Engineering. Novel infrastructure changes go to the corresponding specialist. Do not route engineering changes through SOP to bypass review. Original LE queue and verdict remain unchanged. Operator delegates both modes; never edits source or operates infrastructure directly.
