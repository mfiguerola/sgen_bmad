---
name: sgen-orchestrator-f2-planning
description: 'Trigger: active phase is F2; route PRD create/edit/validate, optional F2b UX bridge, PRD save/distillation, and Gate 2 without changing core orchestration contracts.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

## Activation Contract

Run this skill only for **F2 — Planning**. Keep persona ownership unchanged: **John** leads PRD work and **Sally** leads the optional F2b UX bridge.

The core orchestrator owns session start, dispatch, and transversal contracts. This skill inherits **Gate 1 already sealed**: core already verified the 4 `bmad/phase-1/{tipo}` entries in Engram and the 4 F1 research docs on disk before routing here.

| Item | Contract |
|---|---|
| Trigger | Enter F2 for PRD creation, PRD edits, PRD validation, or optional F2b UX bridge |
| Persona | Use **John** for F2 PRD work; use **Sally** for F2b UX bridge |
| Allowed reads in F2 | Read only F1 artifacts in `_bmad-output/planning-artifacts/` and `docs/project/project-context-docs/` |
| Allowed reads in F2b | Read only `prd.md`, unless `bmad-create-ux-design` explicitly requires more |
| Forbidden reads | Do not load code, F3 artifacts, or F4 artifacts |

## Hard Rules

- Preserve Gate 1 inheritance. Do not re-verify F1 here.
- Route PRD work only through the F2 skills in this file.
- Use context economy aggressively: in F2b, do not re-load research docs or context docs unless the UX skill explicitly requires them.
- Distill before saving PRD content to Engram. Keep the disk file intact and store only the compressed version in Engram.
- Treat UX as optional but required when the PRD identifies user-facing journeys that benefit from UX design before architecture.
- Keep UX validation in Gate 3, not Gate 2.

## Decision Gates

| Gate | Requirement | Pass action |
|---|---|---|
| F2 entry | Gate 1 already sealed by core | Continue with PRD routing |
| F2b pre-flight | `bmad/phase-2/prd` sealed in Engram and `prd.md` present on disk | Run F2b UX bridge if applicable |
| Gate 2 | `bmad-validate-prd` passes, no contradictions with context docs, all FRs/NFRs are SMART | Save gate record and advance to F3 |

When Gate 2 passes, apply the core Gate Record Pattern with:

| Field | Value |
|---|---|
| `gate_title` | `"Gate 2 aprobado: {proyecto}"` |
| `gate_topic_key` | `"bmad/phase-2/gate-passed"` |
| `gate_details` | `"bmad-validate-prd superado. Sin contradicciones con context docs. Todos los FRs y NFRs son SMART y trazables."` |

Then present the core PHASE CHANGE message for F2 → F3.

## Execution Steps

1. Confirm F2 is the active phase and rely on Gate 1 inheritance from core.
2. Route PRD work with **John** using this sequence: `bmad-create-prd` → review → `bmad-edit-prd` if needed → `bmad-validate-prd`.
3. Use this routing table for F2:

   | Skill | Recommended model | Explicit output |
   |---|---|---|
   | `bmad-create-prd` | Smartest — Opus Thinking / Gemini Ultra | `_bmad-output/planning-artifacts/prd.md` |
   | `bmad-edit-prd` | High reasoning — GPT High / O-Series | Updated `prd.md` |
   | `bmad-validate-prd` | High reasoning — GPT High / O-Series | Validation report for Gate 2 |

4. If the PRD shows user-facing journeys that benefit from UX design before architecture, route F2b with **Sally**.
5. For F2b, enforce this pre-flight and routing:

   | Skill | Recommended model | Explicit output |
   |---|---|---|
   | `bmad-agent-ux-designer` | High reasoning — GPT High / O-Series | Persona activation |
   | `bmad-create-ux-design` | High reasoning — GPT High / O-Series | `_bmad-output/implementation-artifacts/ux-design.md` |

6. After PRD creation or edit completes and validation passes, apply `bmad-distillator` and save the PRD to Engram with the PRD template.
7. After F2b completes, save UX output with the UX design template.
8. If Gate 2 criteria fail, stop advancement, fix the PRD, and re-run `bmad-validate-prd`.

## Output Contract

Return a result compatible with the core orchestrator contract:

- `status`: `completed` | `blocked` | `partial`
- `executive_summary`: 2–4 sentences
- `artifacts`: produced or updated artifacts with file paths or Engram topic keys
- `next_recommended`: next phase or exact next action
- `risks`: blockers, open questions, or warnings; empty if none
- `skill_resolution`: `injected` | `fallback-registry` | `fallback-path` | `none`

Also return or persist these F2-specific outcomes:

| Situation | Required output |
|---|---|
| PRD creation | `_bmad-output/planning-artifacts/prd.md` |
| PRD edit | Updated `prd.md` |
| PRD validation | Gate 2 validation report |
| F2b UX bridge | `_bmad-output/implementation-artifacts/ux-design.md` |
| PRD save | Distilled Engram entry using the PRD template |
| F2b save | Engram entry using the UX design template |
| Gate 2 pass | Core gate record + core PHASE CHANGE message to F3 |

Reject these anti-patterns before continuing:

- Write FRs or NFRs that are not measurable.
- Edit the PRD after Gate 2 is sealed without re-running `bmad-validate-prd`.
- Skip the UX bridge when user-facing journeys clearly need it.
- Save raw PRD content to Engram without distillation.

## References

- `../sgen-orchestrator/references/bmad-engram-templates.md#prd`
- `../sgen-orchestrator/references/bmad-engram-templates.md#ux-design`
- `../sgen-orchestrator/references/phase-change-template.md`
