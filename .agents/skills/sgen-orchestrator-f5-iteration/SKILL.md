---
name: sgen-orchestrator-f5-iteration
description: 'Trigger: user explicitly enters F5; apply scope-based context economy, impact routing, retrospective output, Gate 5, and re-entry rules without adding new iteration flows.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

## Activation Contract

Run this skill only for **F5 — Iteration**. Keep persona ownership unchanged: **John** leads by default and **Winston** leads when the change has architectural impact.

The core orchestrator owns session start, dispatch, and transversal contracts. This skill preserves the **F5 pre-flight exception**: F5 has no pre-flight check and is entered only when `{usuario}` explicitly asks for iteration.

| Item | Contract |
|---|---|
| Trigger | `{usuario}` explicitly enters F5 for course correction, retrospective, or PRD adjustment |
| Pre-flight exception | Do not require pre-flight verification before dispatch |
| Persona | Use **John** by default; use **Winston** when impact is architectural |
| Context economy | Read only artifacts directly affected by the change scope |
| Re-entry dependency | Let impact classification determine whether the project returns to F3 or F4 |

## Hard Rules

- Preserve the F5 entry exception. Do not invent a pre-flight gate for F5.
- Classify impact with `{usuario}` before invoking any F5 skill.
- Save the impact classification immediately; it determines re-entry.
- Enforce scope-based context economy: do not pre-load all artifacts "just in case".
- Save retrospective output if `bmad-retrospective` runs.
- Require explicit `{usuario}` confirmation for re-entry after Gate 5.

## Decision Gates

| Gate | Requirement | Pass action |
|---|---|---|
| F5 entry | Explicit user request; no pre-flight check | Continue with impact classification |
| Impact classification | `{usuario}` confirms `arquitectónico` or `story-level` | Save classification and route accordingly |
| Gate 5 | Affected artifacts updated, retrospective saved if applicable, no unresolved blockers in Engram, classification already saved | Save gate record and re-enter the correct prior phase |

When Gate 5 passes, apply the core Gate Record Pattern with:

| Field | Value |
|---|---|
| `gate_title` | `"Gate 5 aprobado: {proyecto}"` |
| `gate_topic_key` | `"bmad/phase-5/gate-passed"` |
| `gate_details` | `"Iteración completada. Artefactos afectados actualizados. Sin blockers abiertos en Engram. Clasificación de impacto confirmada por {usuario}: [arquitectónico / story-level]."` |

## Execution Steps

1. Confirm `{usuario}` explicitly entered F5 and preserve the no-pre-flight exception.
2. Ask `{usuario}` to classify impact with this exact decision:

   > "Esta iteración, ¿impacta a la arquitectura (nuevo módulo, cambio de tech, decisión cross-componente) o es story-level (ajuste contenido en una story o epic)?"

3. Save the classification immediately with the impact-classification template.
4. Apply context economy by scope:

   | Scope | Required reads |
   |---|---|
   | Story-level | Read the affected story, the relevant epic, and the relevant architecture section only |
   | Architectural | Read the PRD, full architecture, and full epics; skip code unless verifying feasibility |

5. Route the work with this table:

   | Skill | Recommended model | When to use | Persona |
   |---|---|---|---|
   | `bmad-correct-course` | Smartest — Opus Thinking / Gemini Ultra | Change crosses module boundaries or alters architecture | Winston |
   | `bmad-correct-course` | High reasoning — GPT High / O-Series | Change is contained within a story or epic | John |
   | `bmad-retrospective` | High reasoning — GPT High / O-Series | Post-sprint or post-release reflection | John |
   | `bmad-edit-prd` | High reasoning — GPT High / O-Series | Update PRD with confirmed scope changes | John |

6. If `bmad-retrospective` runs, save lessons learned with the retrospective template.
7. Before Gate 5, verify there are no unresolved blockers by searching Engram for open decisions related to the change.
8. After Gate 5 passes and `{usuario}` explicitly confirms re-entry, route back by impact:

   | Impact | Re-entry rule |
   |---|---|
   | Architectural | Re-enter F3; `bmad-check-implementation-readiness` must pass again before any F4 story |
   | Story-level | Re-enter F4 directly; no Gate 3 re-check |

9. Present the core PHASE CHANGE message for the destination phase.

## Output Contract

Return a result compatible with the core orchestrator contract:

- `status`: `completed` | `blocked` | `partial`
- `executive_summary`: 2–4 sentences
- `artifacts`: produced or updated artifacts with file paths or Engram topic keys
- `next_recommended`: next phase or exact next action
- `risks`: blockers, open questions, or warnings; empty if none
- `skill_resolution`: `injected` | `fallback-registry` | `fallback-path` | `none`

Also return or persist these F5-specific outcomes:

| Situation | Required output |
|---|---|
| Impact classification | Engram save using the impact-classification template |
| Course correction | Updated affected artifacts only |
| Retrospective | Engram save using topic_key `bmad/phase-5/retrospective` |
| Gate 5 pass | Core gate record |
| Re-entry | Core PHASE CHANGE message to F3 or F4 after explicit `{usuario}` confirmation |

Reject these anti-patterns before continuing:

- Skip impact classification.
- Pre-load all project artifacts.
- Re-enter F4 directly after an architectural-impact change.
- Treat F5 as informal file editing without Gate 5 and explicit `{usuario}` approval.

## References

- `../sgen-orchestrator/references/bmad-engram-templates.md#impact-classification`
- `../sgen-orchestrator/references/bmad-engram-templates.md#retrospective`
- `../sgen-orchestrator/references/phase-change-template.md`
