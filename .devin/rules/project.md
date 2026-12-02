---
trigger: always_on
---

## Project Configuration

This file mirrors project-local identifiers for the rules under `.devin/rules/`.

Canonical source: `project-config.toml`.

- **Project key**: `sgen_bmad`
- **Project mode**: `greenfield`
- **Foundation artifacts root**: `docs/project/`
- **Planning artifacts root**: `_bmad-output/planning-artifacts/`
- **Implementation artifacts root**: `_bmad-output/implementation-artifacts/`

## Workflow Model

This project uses the conceptual BMAD phase model defined in `.devin/rules/workflow.md`.

- **Required greenfield path**: `0 -> 1 -> 2 -> 3 -> 4`

This file mirrors project-local configuration for rule consumption. Update `project-config.toml` first, then run `./install.sh` to propagate synced values.

Workflow governance is defined in `.devin/rules/workflow.md`.
Engram usage is defined in `.devin/rules/engram.md`.

Use `project: "sgen_bmad"` in ALL Engram calls (`mem_save`, `mem_search`, `mem_context`, `mem_session_start`, `mem_session_summary`, `mem_session_end`).
