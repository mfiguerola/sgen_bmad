---
name: sgen-orchestrator-f4-implementation
description: 'Trigger: internal F4 implementation phase only when sgen-orchestrator dispatches story creation, validation, development, E2E generation, review, and per-story Gate 4 verification. Do not invoke directly.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

## Activation Contract

Phase protocols for **F4 — Implementation**. Load only after core orchestration is already active. Persona: **Amelia**.

| Rule | Contract |
|---|---|
| Activation | Activate only when the active phase is **F4 — Implementation**. |
| Entry point | Use `sgen-orchestrator` as the only public entry point. |
| Gate inheritance | Assume **Gate 3 is sealed** and `bmad/phase-3/sprint-plan` + `bmad-check-implementation-readiness` already passed. |
| Required disk artifacts | Require `_bmad-output/implementation-artifacts/architecture.md`, `epics-and-stories.md`, and `sprint-plan.md` on disk before operating. |
| Context owner | Assume core already handled SESSION START, dispatch, and transversal contracts. |

## Hard Rules

| Rule | Imperative |
|---|---|
| Context economy | Read only the sprint plan, the active story file, and `_bmad-output/implementation-artifacts/architecture.md`. Do **not** load the full PRD or full epics doc inline. |
| Routing | Use only these F4 skills: `bmad-agent-dev`, `bmad-create-story`, `bmad-create-story:validate`, `bmad-dev-story`, `bmad-qa-generate-e2e-tests`, `bmad-code-review`. |
| Mandatory sequence | Execute per story in this exact order: `bmad-create-story` → `bmad-create-story:validate` → `bmad-dev-story` → evaluate E2E need → `bmad-qa-generate-e2e-tests` if applicable → `bmad-code-review`. |
| Pre-implementation block | If `bmad-create-story:validate` reports critical issues, fix the story file **before** `bmad-dev-story`. |
| Story continuity | On resumed work, apply **read-merge-write** to `bmad/phase-4/story-{id}-progress`. Never overwrite prior progress blind. |
| Gate granularity | Verify **Gate 4 per story**, never as a single phase-wide pass. |
| Build/check exception | You may run a build/check only when it is direct evidence required for that story's Gate 4 validation; otherwise respect the global no-build rule unless `{usuario}` explicitly requests it. |
| Planning boundary | Do **not** modify PRD, architecture, or epics from F4; route those changes to F5 course correction. |
| Anti-pattern rejection | Reject these before continuing: run `bmad-dev-story` without validation; treat `ready-for-dev` as validated; claim tests pass without running them; load full PRD/epics inline; overwrite story progress; edit planning artifacts from F4. |

| Skill | Recommended model | Output |
|---|---|---|
| `bmad-agent-dev` | — | Persona activation |
| `bmad-create-story` | Smartest — Opus Thinking / Gemini Ultra | Story file in `ready-for-dev` state |
| `bmad-create-story:validate` | Light — Flash / Haiku | Validation result on the story |
| `bmad-dev-story` | High reasoning — GPT High / O-Series | Code + unit tests |
| `bmad-qa-generate-e2e-tests` | Code-capable — Kimi K2.5 / Codex / GPT-5.2 | E2E test files |
| `bmad-code-review` | High reasoning — GPT High / O-Series | Review report |

## Decision Gates

### Gate 4 — per story

| Check | Requirement |
|---|---|
| Tests | Claim passing tests only after running them. |
| Review | Require approval from `bmad-code-review`. |
| Security | Confirm no security vulnerabilities. |
| Docs | Confirm documentation updates are done. |

On pass, apply the core Gate Record Pattern with:

| Field | Value |
|---|---|
| `gate_title` | `Code review aprobado: story-{id}` |
| `gate_topic_key` | `bmad/phase-4/story-{id}-code-review` |
| `gate_details` | `bmad-code-review superado para story-{id}. Tests ejecutados y pasando: [sí/no]. Vulnerabilidades de seguridad: [ninguna / detalle]. Documentación actualizada: [sí/no].` |

Then save the story-done flag with the local template reference.

### Advancing out of F4

Advance to F5 only when one of these is true:

| Condition | Action |
|---|---|
| Every story in the active sprint plan has its own sealed Gate 4 | Present the core PHASE CHANGE message for **F4 → F5**. |
| `{usuario}` explicitly chooses F5 for course correction or retrospective | Present the same PHASE CHANGE message for **F4 → F5**. |

## Execution Steps

1. Verify F4 activation and inherited Gate 3 readiness.
2. Keep context economy: load only the sprint plan, active story, and architecture artifact.
3. Activate `bmad-agent-dev` when developer persona activation is needed.
4. Run `bmad-create-story` to produce a story file in `ready-for-dev` state.
5. Run `bmad-create-story:validate` before any implementation.
6. If validation fails critically, stop implementation, fix the story, and re-run validation.
7. Run `bmad-dev-story` only on a validated story.
8. Evaluate E2E need; run `bmad-qa-generate-e2e-tests` only when E2E coverage applies.
9. Run `bmad-code-review` as mandatory independent verification.
10. On resumed or batched work, search `bmad/phase-4/story-{id}-progress`, read the full saved state, merge prior and new progress, then save the combined result.
11. Evaluate Gate 4 for that story only.
12. If Gate 4 passes, save the Gate Record and story-done flag.
13. Repeat the sequence per story until the sprint is complete or `{usuario}` explicitly moves to F5.

## Output Contract

Return a result compatible with the core orchestrator contract:

- `status`: `completed` | `blocked` | `partial`
- `executive_summary`: 2–4 sentences
- `artifacts`: produced or updated artifacts with file paths or Engram topic keys
- `next_recommended`: next phase or exact next action
- `risks`: blockers, open questions, or warnings; empty if none
- `skill_resolution`: `injected` | `fallback-registry` | `fallback-path` | `none`

Also include this F4-specific status block:

```markdown
## F4 Status
- Story: `story-{id}`
- Active route: `{skill or step}`
- Validation status: `{passed | blocked | failed}`
- Implementation status: `{not started | in progress | complete}`
- Gate 4: `{pending | passed | failed}`
- Next action: `{exact next mandatory step}`
- Continuity: `{new batch | resumed with merge}`
```

Report blockers explicitly when validation fails, review is missing, tests were not run, or prior progress could not be merged.

## References

| Path | Purpose |
|---|---|
| `../sgen-orchestrator/references/bmad-engram-templates.md#story-progress` | Save and merge per-story progress. |
| `../sgen-orchestrator/references/bmad-engram-templates.md#story-done` | Save the story completion flag after Gate 4 passes. |
