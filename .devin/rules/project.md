---
trigger: always_on
---

## Project Configuration

This file is the single source of truth for project-local identifiers and paths used by the other files in `.devin/rules/`.

- **Project key**: `sgen_master_bmad`
- **Project mode**: `greenfield`
- **Foundation artifacts root**: `docs/project/`
- **Planning artifacts root**: `_bmad-output/planning-artifacts/`
- **Implementation artifacts root**: `_bmad-output/implementation-artifacts/`

## Workflow Model

This project uses the conceptual BMAD phase model defined in `.devin/rules/workflow.md`.

- **Required greenfield path**: `0 -> 1 -> 2 -> 3 -> 4`

This file defines project-local configuration only.

Workflow governance is defined in `.devin/rules/workflow.md`.
Engram usage is defined in `.devin/rules/engram.md`.

Use `project: "sgen_master_bmad"` in ALL Engram calls (`mem_save`, `mem_search`, `mem_context`, `mem_session_start`, `mem_session_summary`, `mem_session_end`).
