---
name: sgen-orchestrator-f3-solutioning
description: 'Trigger: active phase is F3; route architecture, epics, sprint planning, readiness, save/distillation, and Gate 3 in the mandatory solutioning sequence.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

## Activation Contract

Run this skill only for **F3 — Solutioning**. Keep persona ownership unchanged: **Winston** leads the phase.

The core orchestrator owns session start, dispatch, and transversal contracts. This skill inherits **Gate 2 already sealed**. Core also owns the per-skill pre-flight verification before each invocation.

| Item | Contract |
|---|---|
| Trigger | Enter F3 for architecture, epics and stories, sprint planning, or readiness |
| Persona | Use **Winston** |
| Allowed reads | Read `prd.md` and `ux-design.md` only if F2b was executed |
| Forbidden reads | Do not load context docs, F1 research artifacts, code, or F4 artifacts |
| Sequence | Enforce architecture → epics-and-stories → sprint-planning → readiness |

## Hard Rules

- Preserve Gate 2 inheritance. Do not re-open F2 gate logic here.
- Enforce context economy. Do not load extra artifacts outside the allowed F3 scope.
- Preserve the mandatory sequence. Do not reorder solutioning steps.
- Apply `bmad-distillator` before saving large artifacts to Engram. Keep disk files intact and store compressed versions in Engram.
- Treat `bmad-check-implementation-readiness` as the formal Gate 3 gate-keeper, not an optional sanity check.
- Save architecture per component with distinct topic keys. Do not overwrite architecture components under one shared key.

## Decision Gates

| Gate | Requirement | Pass action |
|---|---|---|
| F3 entry | Gate 2 already sealed by core | Continue with F3 routing |
| Architecture pre-flight | `bmad/phase-2/prd` sealed and `prd.md` on disk | Run architecture |
| Epics pre-flight | `bmad/phase-3/architecture/*` exists and `architecture.md` on disk | Run epics and stories |
| Sprint pre-flight | `bmad/phase-3/epics` exists and `epics-and-stories.md` on disk | Run sprint planning |
| Gate 3 | Readiness passes without gaps; architecture covers PRD; UX covers journeys if F2b ran; epics include stories with acceptance criteria | Save gate record and advance to F4 |

When Gate 3 passes, apply the core Gate Record Pattern with:

| Field | Value |
|---|---|
| `gate_title` | `"Gate 3 aprobado: {proyecto}"` |
| `gate_topic_key` | `"bmad/phase-3/readiness-check"` |
| `gate_details` | `"bmad-check-implementation-readiness superado sin gaps. Arquitectura cubre todos los requisitos del PRD: [sí/no — detalle]. UX cubre todos los user journeys (si aplica): [sí/no/no aplica]. Todos los epics tienen historias con criterios de aceptación: [sí/no — detalle]."` |

Then present the core PHASE CHANGE message for F3 → F4.

## Execution Steps

1. Confirm F3 is the active phase and rely on Gate 2 inheritance from core.
2. Use this routing table exactly:

   | Skill | Recommended model | Required pre-flight | Explicit output |
   |---|---|---|---|
   | `bmad-agent-architect` | — | Gate 2 sealed | Persona activation |
   | `bmad-create-architecture` | Smartest — Opus Thinking / Gemini Ultra | `bmad/phase-2/prd` sealed + `prd.md` on disk | `_bmad-output/implementation-artifacts/architecture.md` |
   | `bmad-create-epics-and-stories` | High reasoning — GPT High / O-Series | `bmad/phase-3/architecture/*` + `architecture.md` on disk | `_bmad-output/implementation-artifacts/epics-and-stories.md` |
   | `bmad-sprint-planning` | High reasoning — GPT High / O-Series | `bmad/phase-3/epics` + `epics-and-stories.md` on disk | `_bmad-output/implementation-artifacts/sprint-plan.md` |
   | `bmad-check-implementation-readiness` | High reasoning — GPT High / O-Series | Architecture, epics, and sprint artifacts complete | Gate 3 readiness report |

3. Run the mandatory sequence: architecture → epics-and-stories → sprint-planning → readiness check.
4. After `bmad-create-architecture`, distill and save each architecture component with the architecture-decision template.
5. After `bmad-create-epics-and-stories`, distill and save with the epics template.
6. After `bmad-sprint-planning`, distill and save with the sprint-plan template.
7. If readiness reports gaps, stop advancement, fix the corresponding artifact, and re-run `bmad-check-implementation-readiness`.

## Output Contract

Return a result compatible with the core orchestrator contract:

- `status`: `completed` | `blocked` | `partial`
- `executive_summary`: 2–4 sentences
- `artifacts`: produced or updated artifacts with file paths or Engram topic keys
- `next_recommended`: next phase or exact next action
- `risks`: blockers, open questions, or warnings; empty if none
- `skill_resolution`: `injected` | `fallback-registry` | `fallback-path` | `none`

Also return or persist these F3-specific outcomes:

| Situation | Required output |
|---|---|
| Architecture | `_bmad-output/implementation-artifacts/architecture.md` + distilled architecture decision saves |
| Epics and stories | `_bmad-output/implementation-artifacts/epics-and-stories.md` + distilled epics save |
| Sprint planning | `_bmad-output/implementation-artifacts/sprint-plan.md` + distilled sprint-plan save |
| Readiness | Gate 3 readiness report |
| Gate 3 pass | Core gate record + core PHASE CHANGE message to F4 |

Reject these anti-patterns before continuing:

- Reorder the sequence.
- Treat `bmad-check-implementation-readiness` as optional.
- Re-load PRD content from disk when the distilled version in Engram already satisfies context economy.
- Save every architecture component under the same `topic_key`.

## References

- `../sgen-orchestrator/references/bmad-engram-templates.md#architecture-decision`
- `../sgen-orchestrator/references/bmad-engram-templates.md#epics`
- `../sgen-orchestrator/references/bmad-engram-templates.md#sprint-plan`
- `../sgen-orchestrator/references/phase-change-template.md`
