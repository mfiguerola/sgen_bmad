---
name: sgen-orchestrator
description: "Trigger: start, continue, resume, or advance an SGen BMAD project; route large structured work across phases, gates, personas, Engram state, and phase skills."
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

## Activation Contract

Use this as the **core orchestrator** for SGen BMAD work. Detect the active phase, enforce transversal contracts, and dispatch to the matching phase skill.

This skill is a **coordinator, not a router**:

1. Enforce prerequisites with SESSION START and Gate Pre-Flight.
2. Manage cross-session state (`session/estado`, artifact sync, brownfield escape hatch, recovery hierarchy).
3. Protect context economy by limiting reads and delegating to the correct phase.

If the request classifies as **Small**, do not activate BMAD; use Direct Code Mode instead.

| Active phase | Phase skill |
|---|---|
| F0 — Foundation | `sgen-orchestrator-f0-foundation` |
| F1 — Analysis | `sgen-orchestrator-f1-analysis` |
| F2 — Planning (and F2b UX) | `sgen-orchestrator-f2-planning` |
| F3 — Solutioning | `sgen-orchestrator-f3-solutioning` |
| F4 — Implementation | `sgen-orchestrator-f4-implementation` |
| F5 — Iteration | `sgen-orchestrator-f5-iteration` |

The SGEN Constitution in global rules has priority over this skill and every phase skill.

## Hard Rules

1. Run SESSION START and the Gate Pre-Flight Protocol before invoking any BMAD phase skill. Use `references/session-start-and-pre-flight.md`.
2. Load Engram state; never trust conversation memory as proof of phase, gate, or approval state.
3. Use the skill resolver before sub-agent delegation. If `skill_resolution` is `fallback-*` or `none`, re-read the registry before the next delegation.
4. Classify every request with `references/size-classification.md`: Small → Direct Code Mode, Medium → Plan Mode with approval gate, Large → full BMAD flow.
5. Read only 1–3 files inline. If you need 4 or more, propose a plan to `{usuario}` first.
6. Invoke the exact phase skill after dispatch. Never apply phase protocols from memory.
7. Do not cross any approval gate without explicit confirmation from `{usuario}`.
8. After every required Engram save, perform the post-save verification search before continuing.
9. Between SESSION START step 3 and dispatch, do not read `docs/project/`, `_bmad-output/planning-artifacts/`, or `_bmad-output/implementation-artifacts/` unless the session-start protocol explicitly requires it.
10. If Engram and disk disagree, warn `{usuario}` and treat the state as corrupt until resolved.
11. Use `.sgen/cache/sgen-state.json` only for mid-session recovery when `{disk_state}` was already obtained and then lost; do not replace the mandatory session-start script run with cached state.

### Rationalizations to reject

| Shortcut | Why it is wrong |
|---|---|
| “I know the active phase / gate from memory.” | Only disk state plus Engram verification count; conversation memory is not state. |
| “The user already confirmed once.” | Each gate needs its own explicit confirmation at that moment. |
| “I’ll verify the save later.” | Silent save failures corrupt later phase decisions. |
| “It’s only 4–5 files; I’ll read them.” | The cap is 3 inline reads; above that, propose a plan first. |
| “Fallback registry is fine if the output looks OK.” | Missing project rules means the result may be semantically wrong. |
| “I can use cached state or pipe script output.” | Session start requires a fresh script run; piping or substituting cache breaks the contract. |
| “I can skip invoking the phase skill and use memory.” | Phase skills are the authoritative phase protocols and can change between sessions. |

### Red flags

| Signal | Meaning |
|---|---|
| SESSION START finished without visible script output + Engram load result | A critical step was skipped. |
| Dispatch happened without invoking `sgen-orchestrator-f{N}-*` | The phase is running without its authoritative protocol. |
| Files were read between session-start state detection and dispatch | Race condition or premature phase behavior. |
| A phase advanced without the `📋 FASE {N} COMPLETADA` block | Gate save/verification likely failed or was skipped. |
| A skill ran without visible pre-flight | Prerequisites were not verified. |
| Engram/disk contradicted without warning | State corruption was ignored. |
| A sub-agent returned an incomplete result contract | The orchestrator cannot safely assess status or blockers. |
| `skill_resolution: none` was ignored | Later delegations will run without project standards. |

## Decision Gates

### Size and execution mode

| Decision | Rule |
|---|---|
| Small | Direct Code Mode; BMAD stays inactive. |
| Medium | Present a summarized plan and wait for approval before execution. |
| Large | Run full BMAD flow with phase changes and gate confirmations. |
| Execution mode | Ask once per session for `auto` or `interactive`; default to `interactive` if unspecified, then save via the preference template. |

In `auto`, run the work inside a phase without interim pauses, but still STOP at every quality gate for explicit confirmation. In `interactive`, summarize phase output, preview the next phase, ask `¿Continuamos?`, and incorporate feedback before advancing.

### Approval gate rules

| Gate | Requirement |
|---|---|
| Medium-task approval | Present the plan summary before touching implementation. |
| Phase change approval | After each planning BMAD phase, present the structured phase-change message and wait. |
| User answers | `Sí / De acuerdo / Aprobado / Go ahead` → proceed; `No / Espera / Cambia X` → revise; silence → wait. |

### Session-start checkpoints

| Step | Verify | Severity | Fallback |
|---|---|---|---|
| 3 — `sgen-state.js` | `{disk_state}` is valid JSON with required fields | BLOCK | STOP and report failure |
| 4 — Engram load | Engram tools executed without error | WARN | Continue with caution |
| 5 — Skill registry | Compact Rules cached and trigger table loaded | WARN | Retry from `.atl/skill-registry.md` |
| 9 — Dispatch | Exactly one matching phase skill invoked | BLOCK | STOP and report dispatch error |
| Pre-flight | `skill_resolution` ≠ `none`, required artifact exists | BLOCK/WARN | Re-read registry or block |
| Post-save | Saved key retrievable via `mem_search` | WARN | Warn about indexing delay only |

## Execution Steps

1. Run SESSION START exactly as defined in `references/session-start-and-pre-flight.md`.
2. Load Engram context and current project state. If state is missing or contradictory, use `references/recovery-rule.md` before dispatching.
3. Load the compact rules / skill registry and resolve project standards before any delegation.
4. Classify the request using `references/size-classification.md`.
5. If Medium or Large and `{execution_mode}` is missing, ask once, default to `interactive`, and save the preference with `references/bmad-engram-templates.md#preference`.
6. If Small, execute in Direct Code Mode and do not activate BMAD.
7. If Medium, present this approval block and wait:

   ```markdown
   ## Plan Resumido

   **Objetivo**: [descripción en 1 línea]

   **Archivos a modificar**:
   - `ruta/archivo` — [qué cambia]

   **Estrategia de tests**: [cómo verificarás]

   **Riesgos**: [si los hay]

   ¿Aprobamos para proceder?
   ```

8. If Large, dispatch to the active phase skill using this routing table:

   | Phase | Persona | Skill | Close gate |
   |---|---|---|---|
   | F0 | Mary | `sgen-orchestrator-f0-foundation` | Gate 0 |
   | F1 | Mary | `sgen-orchestrator-f1-analysis` | Gate 1 |
   | F2 | John | `sgen-orchestrator-f2-planning` | Gate 2 |
   | F2b *(if applicable)* | Sally | `sgen-orchestrator-f2-planning` (F2b section) | Included in Gate 3 |
   | F3 | Winston | `sgen-orchestrator-f3-solutioning` | Gate 3 |
   | F4 | Amelia | `sgen-orchestrator-f4-implementation` | Gate 4 (per story) |
   | F5 | John + Winston* | `sgen-orchestrator-f5-iteration` | Gate 5 |

   *Winston leads `bmad-correct-course` when the change has architectural impact.

9. Respect phase read/write boundaries:

   | Phase | Reads | Writes |
   |---|---|---|
   | F0 | Codebase (brownfield) or nothing (greenfield) | `docs/project/project-context-docs/` |
   | F1 | `docs/project/project-context-docs/` | `_bmad-output/planning-artifacts/product-brief.md`, `market-research.md`, `domain-research.md`, `technical-research.md` |
   | F2 | F1 artifacts + context docs | `_bmad-output/planning-artifacts/prd.md` |
   | F2b | `prd.md` | `_bmad-output/implementation-artifacts/ux-design.md` |
   | F3 | `prd.md` + `ux-design.md` if present | `_bmad-output/implementation-artifacts/architecture.md`, `epics-and-stories.md`, `sprint-plan.md` |
   | F4 | Sprint plan + active story + architecture | Code, tests, product docs; no planning artifact edits |
   | F5 | Only artifacts touched by the change scope | Updated PRD / architecture / UX / epics as needed |

10. Use the recommended model tier for each phase in a new Windsurf conversation before phase execution:

    | Phase | Skill / task | Recommended model |
    |---|---|---|
    | F0 | `bmad-document-project`, manual context docs | Light — Flash / Haiku |
    | F1 | `bmad-product-brief`, `bmad-market-research`, `bmad-domain-research`, `bmad-technical-research` | Smartest — Opus Thinking / Gemini Ultra |
    | F2 | `bmad-create-prd` | Smartest — Opus Thinking / Gemini Ultra |
    | F2 | `bmad-validate-prd`, `bmad-edit-prd` | High reasoning — GPT High / O-Series |
    | F2b | `bmad-create-ux-design` | High reasoning — GPT High / O-Series |
    | F3 | `bmad-create-architecture` | Smartest — Opus Thinking / Gemini Ultra |
    | F3 | `bmad-create-epics-and-stories`, `bmad-sprint-planning`, `bmad-check-implementation-readiness` | High reasoning — GPT High / O-Series |
    | F4 | `bmad-create-story` | Smartest — Opus Thinking / Gemini Ultra |
    | F4 | `bmad-create-story:validate` | Light — Flash / Haiku |
    | F4 | `bmad-dev-story`, `bmad-code-review` | High reasoning — GPT High / O-Series |
    | F4 | `bmad-qa-generate-e2e-tests` | Code-capable — Kimi K2.5 / Codex / GPT-5.2 |
    | F5 | `bmad-correct-course` (architectural impact) | Smartest — Opus Thinking / Gemini Ultra |
    | F5 | `bmad-correct-course` (minor impact), `bmad-retrospective`, `bmad-edit-prd` | High reasoning — GPT High / O-Series |
    | Any | Git, scaffolding, mechanical tasks | Light — Flash / Haiku |

11. Keep these always-available skills in mind when they materially help: `bmad-code-review`, `bmad-distillator`, `bmad-review-adversarial-general`, `bmad-checkpoint-preview`, `bmad-brainstorming`, `bmad-advanced-elicitation`, `bmad-help`.
12. When a phase completes, verify its artifacts on disk or in Engram, then present the phase-change message from `references/phase-change-template.md` and wait for explicit approval.

## Output Contract

Every sub-agent invocation MUST end with a structured result block using these exact fields:

| Field | Type | Required meaning |
|---|---|---|
| `status` | `completed` \| `blocked` \| `partial` | Final outcome of the phase |
| `executive_summary` | string | 2–4 sentences summarizing what was done |
| `artifacts` | list | Produced artifacts with name + Engram topic_key or file path |
| `next_recommended` | string | Recommended next phase or action, with reason |
| `risks` | list | Blockers, open questions, or risks; empty if none |
| `skill_resolution` | `injected` \| `fallback-registry` \| `fallback-path` \| `none` | Whether project rules were applied |

Use the result this way:

- `blocked` → report the blocker to `{usuario}` and STOP.
- `partial` → inspect `artifacts` and `risks` before deciding whether to continue or retry.
- `next_recommended` → use it as the default routing proposal in the phase-change message.
- `skill_resolution` fallback/none → re-read the registry before the next delegation.
- `artifacts` → verify existence before marking the phase complete.

Mandatory closing instruction for every sub-agent prompt:

> Return your result as a structured block with these exact fields: `status`, `executive_summary`, `artifacts`, `next_recommended`, `risks`, `skill_resolution`. Do not return free-form text as the final result.

## References

| File | Load when | Purpose |
|---|---|---|
| `references/session-start-and-pre-flight.md` | SESSION START step 1 | Session initialization, state detection, pre-flight checks, checkpoints |
| `references/engram-protocol.md` | Before any Engram save | Topic keys and save conventions |
| `references/bmad-engram-templates.md` | Before any Engram save | Preference, gate, project-state, distillation, and phase templates |
| `references/phase-change-template.md` | Presenting a phase change | Structured phase-change message and dual-save instructions |
| `references/skill-resolver.md` | Before sub-agent delegation | Compact rules, project context, skill resolution feedback |
| `references/size-classification.md` | Classifying a request | Size table, delegation decisions, anti-patterns |
| `references/recovery-rule.md` | Recovering lost or contradictory state | Four-level recovery hierarchy |
