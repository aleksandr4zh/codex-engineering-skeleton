---
name: llm-wiki
description: Maintain atomic linked project knowledge in Open Knowledge Format v0.2.
---

# LLM Wiki / OKF

Root bundle: `.ces/memory/wiki/`. Root `index.md` declares `okf_version: "0.2"`; other index.md files have no frontmatter. Maintain a date-grouped `log.md` (newest first). Non-reserved concept pages require YAML frontmatter with nonempty `type`; use `title`, `description`, and applicable documented metadata. Store raw sources separately under `.ces/memory/sources/`; cite stable source paths, Git revisions or URLs in the document. Do not modify raw sources. Create categories dynamically; no mandatory domain-specific taxonomy. Add relative Markdown links between concepts; check links after updates. A minimal page:

```markdown
---
type: decision
title: Project decision
---

# Project decision

Decision, rationale, evidence and date.
```

Ingest: read sources, recall existing concepts, create/update atomic pages and index, append log entry. Query: index first, follow relevant links only. Lint: locate contradictions, stale facts, orphaned links; correct with evidence and preserve uncertainty. Use Mnemosyne for short searchable facts and pointers, not a duplicate of entire Wiki. See https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md and https://ai4dev.ru/posts/llm-wiki-vs-google-okf-guide/.
