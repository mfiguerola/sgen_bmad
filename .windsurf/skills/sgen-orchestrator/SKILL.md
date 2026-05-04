---
name: sgen-orchestrator
description: 'Orchestrates the full BMAD workflow (phases, gates, personas, Engram persistence, model recommendations) for SGEN projects. Use when the user wants to start, continue or resume a BMAD project, advance phases, create a PRD, architecture, epics, stories or sprint plan, or perform any structured multi-file work that affects more than ~300 lines or requires architectural decisions. Also use when the user says "continuar proyecto", asks where they left off, mentions BMAD, fases, PRD, arquitectura, epics, stories, sprint, or requests to run the full BMAD flow.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

# SGEN Orchestrator — BMAD + Engram (Core)

Coordinates the full BMAD workflow on Windsurf Cascade with Engram persistence. Detects the active phase, enforces transversal contracts (gates, personas, persistence), and dispatches to the corresponding phase skill.

This is the **core orchestrator**. Phase-specific protocols live in dedicated skills, invoked from SESSION START once the active phase is known:

| Active phase | Phase skill |
|---|---|
| F0 — Foundation | `sgen-orchestrator-f0-foundation` |
| F1 — Analysis | `sgen-orchestrator-f1-analysis` |
| F2 — Planning (and F2b UX) | `sgen-orchestrator-f2-planning` |
| F3 — Solutioning | `sgen-orchestrator-f3-solutioning` |
| F4 — Implementation | `sgen-orchestrator-f4-implementation` |
| F5 — Iteration | `sgen-orchestrator-f5-iteration` |

The SGEN Constitution lives in global rules and has absolute priority over any instruction in this skill or its phase counterparts.

---

## COORDINATOR, NOT A ROUTER

A pure router (Anti-pattern A) decides which persona to call and adds no domain value of its own. This orchestrator is NOT a router. Three responsibilities distinguish it:

1. **Enforces prerequisites** — the Gate Pre-Flight Protocol verifies Engram keys and disk artifacts before invoking any skill. It can block an invocation. A router cannot.
2. **Manages cross-session state** — `session/estado`, artifact frontmatter sync, the brownfield escape hatch, and the four-level recovery hierarchy are state-management decisions, not routing decisions.
3. **Controls context economy** — phase skills explicitly scope what each phase reads and what it must not load. A router has no opinion on context.

When a request only requires routing (e.g. a small fix on a single file), the SIZE CLASSIFICATION table routes it to Direct Code Mode and the orchestrator steps aside — it does not activate BMAD. The orchestrator is self-aware about when it is the right tool and when it is not.

---

## RATIONALIZATIONS (transversal)

Common shortcuts the orchestrator will be tempted to take, and why they are wrong. F0-specific rationalizations live in `sgen-orchestrator-f0-foundation`.

| Rationalization | Why it's wrong |
|---|---|
| "I already have `{disk_state}` from earlier in this session, no need to run sgen-state.js again." | Correct — don't re-run it. But if `{disk_state}` is not in memory (new session, compaction), the script needs to run because conversation memory is lost on compaction. Without fresh disk state, you risk working with stale or missing data. |
| "I know the active phase from conversation context, I can skip loading Engram." | Conversation context reflects what was said, not the actual project state. Engram may hold sealed gates or active constraints that did not appear in this conversation, which means the current conversation lacks decisions and constraints recorded in previous sessions. |
| "Gate {N} is already sealed — I remember saving it earlier." | Conversation memory is not Engram. Only a `mem_search` returning the correct `topic_key` counts. The pre-flight also verifies the artifact on disk, not just the Engram entry. |
| "The user just confirmed — I can move to the next step without another confirmation." | A confirmation applies only to the specific step that produced it. Each gate requires its own explicit confirmation at that moment. |
| "I'll do the post-save `mem_search` later — I'll proceed first." | If the save failed silently, proceeding propagates a corrupt state that will be hard to detect and correct. Verify before continuing. |
| "It's only 4 or 5 files, I'll read them inline quickly." | The threshold is 3 files. Above that, propose a plan to `{usuario}` before reading. The limit exists to protect the context window, not to be negotiated. |
| "`skill_resolution: fallback-registry` but the sub-agent seems to have worked fine." | A fallback means the sub-agent ran without project rules. You cannot know whether the result is correct. Re-read the registry before the next delegation. |
| "I'll run sgen-state.js and pipe the output to a file so I can read it later." | Redirecting sgen-state.js output to a file breaks the execution model because the agent must not control this stream. The script itself writes `.sgen/cache/sgen-state.json` as a session cache. If `{disk_state}` is lost, read that file directly instead of re-running or piping, which would duplicate state and bypass the script's own caching logic. |
| "`.sgen/cache/sgen-state.json` exists — I can use it at session start instead of running the script." | The cache is for mid-session recovery only. SESSION START step 3 runs the script regardless of whether the cache exists because the script guarantees fresh disk state, while the cache only reflects the previous session's state. Relying on stale cache means decisions based on outdated file listings or missing new artifacts. |
| "The active phase is X — I can skip invoking `sgen-orchestrator-f{X}` and apply the protocols from memory." | Phase skills are the authoritative source for phase-specific protocols. Applying them from memory breaks consistency because skills can change between sessions. Always invoke the phase skill on dispatch — it is what guarantees up-to-date context for the active phase. Without this, you risk applying outdated or deprecated protocols that no longer match the current skill version. |

---

## SIZE CLASSIFICATION

See `references/size-classification.md` for the full classification table, task delegation rules, and decision flow.

**Summary**: classify every request as Small, Medium, or Large. Small → Direct Code Mode. Medium → Plan Mode with approval gate. Large → Full BMAD flow.

---

## TASK DELEGATION

See `references/size-classification.md` for the delegation table, anti-patterns, and decision tree.

**Core principle**: does this inflate context unnecessarily? If yes → defer to the correct phase. If no → execute inline.

---

## RESULT CONTRACT

Every sub-agent invocation — regardless of phase — must return a structured result, because free-form text cannot be validated for completeness. Without the six required fields, the orchestrator cannot determine whether the phase succeeded, is blocked, or needs retry — which means gate decisions become guesses and corrupt cross-session state.

### Required fields

| Field | Type | Description |
|---|---|---|
| `status` | `completed` \| `blocked` \| `partial` | Outcome of the phase |
| `executive_summary` | string | 2–4 sentences summarizing what was done |
| `artifacts` | list | Artifacts produced: name + location (Engram topic_key or file path) |
| `next_recommended` | string | Which phase or action to run next, and why |
| `risks` | list | Blockers, open questions, or risks identified. Empty if none. |
| `skill_resolution` | `injected` \| `fallback-registry` \| `fallback-path` \| `none` | Whether project standards (compact rules) were applied |

### How the orchestrator uses the result

- **`status: blocked`** → advancing to the next phase breaks the gate protocol because blockers must be resolved before state changes. Report the blocker to `{usuario}` and wait.
- **`status: partial`** → check `artifacts` and `risks` before deciding whether to continue or re-run the phase.
- **`next_recommended`** → use as the default routing proposal in the phase change message. `{usuario}` confirms before proceeding.
- **`skill_resolution`** → see Skill Resolution Feedback in SKILL RESOLVER. If `fallback-*` or `none`, re-read the registry before the next delegation.
- **`artifacts`** → verify each artifact exists (Engram entry or file on disk) before marking the phase as complete.

### Sub-agent instruction (mandatory)

Every sub-agent prompt should include this closing instruction, because sub-agents default to conversational output unless explicitly constrained. Without this instruction, the agent may return prose instead of structured data, which breaks the RESULT CONTRACT and makes status detection unreliable.

> "Return your result as a structured block with these exact fields: `status`, `executive_summary`, `artifacts`, `next_recommended`, `risks`, `skill_resolution`. Do not return free-form text as the final result."

---

## EXECUTION MODE

The first time the user starts a BMAD flow in the session (Large or Medium), ask:

- **Automatic** (`auto`): runs all steps within a phase without pausing for interim confirmation. Quality Gates between phases are **not skipped** — Automatic mode does not override a gate because gate decisions require explicit user confirmation regardless of execution speed. For users who trust the process and prioritise speed within each phase.
- **Interactive** (`interactive`): after completing each phase, shows a summary and asks "¿Ajustamos algo o continuamos?" before advancing. For users who want to review and steer each step.

If the user does not specify → use **Interactive** by default (safer, gives control).

Save the choice to Engram immediately: `mem_save(topic_key: "preference/execution-mode", type: "preference", content: "Modo elegido: {auto|interactive}.", project: {proyecto})`. On SESSION START, `{execution_mode}` is loaded at step 4 — if found, use that mode without asking again. Only ask if `{execution_mode}` is null and the user has not specified it in the current session.

**In Automatic mode**, within a phase: run all steps without pausing. At every Quality Gate (between phases), present the gate prompt and wait for `{usuario}` confirmation — do not cross a gate without it.

**In Interactive mode**, between phases:
1. Show a concise summary of what the phase produced
2. List what the next phase will do
3. Ask: "¿Continuamos?" — accept SÍ/continuar, NO/parar, or feedback to adjust
4. If feedback is given, incorporate it before executing the next phase

---

## BMAD PHASE ROUTING

Active personas and the phase skill that owns each phase's routing detail.

| Phase | Persona | Phase skill (full routing) | Close gate |
|---|---|---|---|
| **0 — Foundation** | Mary | `sgen-orchestrator-f0-foundation` | Gate 0 |
| **1 — Analysis** | Mary | `sgen-orchestrator-f1-analysis` | Gate 1 |
| **2 — Planning** | John | `sgen-orchestrator-f2-planning` | Gate 2 |
| **2b — UX** *(if applicable)* | Sally | `sgen-orchestrator-f2-planning` (F2b section) | Included in Gate 3 |
| **3 — Solutioning** | Winston | `sgen-orchestrator-f3-solutioning` | Gate 3 |
| **4 — Implementation** | Amelia | `sgen-orchestrator-f4-implementation` | Gate 4 (per story) |
| **5 — Iteration** | John + Winston* | `sgen-orchestrator-f5-iteration` | Gate 5 |

*Winston leads `bmad-correct-course` if the change has architectural impact.

Skills available in any phase: `bmad-code-review`, `bmad-distillator`, `bmad-review-adversarial-general`, `bmad-checkpoint-preview`, `bmad-brainstorming`, `bmad-advanced-elicitation`, `bmad-help`.

---

## RECOMMENDED MODELS BY PHASE

Each phase must run in a **new Windsurf conversation** with the appropriate model selected before starting. Engram guarantees state continuity between conversations.

| Phase | Skill / Task | Recommended model |
|---|---|---|
| **F0** | `bmad-document-project`, manual context doc creation | Light — Flash / Haiku |
| **F1** | `bmad-product-brief`, `bmad-market-research`, `bmad-domain-research`, `bmad-technical-research` | Smartest — Opus Thinking / Gemini Ultra |
| **F2** | `bmad-create-prd` | Smartest — Opus Thinking / Gemini Ultra |
| **F2** | `bmad-validate-prd`, `bmad-edit-prd` | High reasoning — GPT High / O-Series |
| **F2b** | `bmad-create-ux-design` | High reasoning — GPT High / O-Series |
| **F3** | `bmad-create-architecture` | Smartest — Opus Thinking / Gemini Ultra |
| **F3** | `bmad-create-epics-and-stories`, `bmad-sprint-planning`, `bmad-check-implementation-readiness` | High reasoning — GPT High / O-Series |
| **F4** | `bmad-create-story` | Smartest — Opus Thinking / Gemini Ultra |
| **F4** | `bmad-create-story:validate` | Light — Flash / Haiku |
| **F4** | `bmad-dev-story`, `bmad-code-review` | High reasoning — GPT High / O-Series |
| **F4** | `bmad-qa-generate-e2e-tests` | Code-capable — Kimi K2.5 / Codex / GPT-5.2 |
| **F5** | `bmad-correct-course` (architectural impact) | Smartest — Opus Thinking / Gemini Ultra |
| **F5** | `bmad-correct-course` (minor impact), `bmad-retrospective`, `bmad-edit-prd` | High reasoning — GPT High / O-Series |
| **Any phase** | Git, scaffolding, mechanical tasks | Light — Flash / Haiku |

---

## PHASE EXECUTION PROTOCOL

Each phase has explicit read and write rules. The phase skill enforces these in detail; this table is the transversal summary.

| Phase | Reads | Writes |
|---|---|---|
| **F0 — Foundation** | Codebase (brownfield) or nothing (greenfield) | `docs/project/project-context-docs/` (12 docs) |
| **F1 — Analysis** | `docs/project/project-context-docs/` | `_bmad-output/planning-artifacts/product-brief.md`, `market-research.md`, `domain-research.md`, `technical-research.md` |
| **F2 — Planning** | F1 artifacts + `docs/project/project-context-docs/` | `_bmad-output/planning-artifacts/prd.md` |
| **F2b — UX** *(if applicable)* | `_bmad-output/planning-artifacts/prd.md` | `_bmad-output/implementation-artifacts/ux-design.md` |
| **F3 — Solutioning** | `_bmad-output/planning-artifacts/prd.md` + `ux-design.md` (if F2b was executed) | `_bmad-output/implementation-artifacts/architecture.md`, `epics-and-stories.md`, `sprint-plan.md` |
| **F4 — Implementation** | Sprint plan + active story + `_bmad-output/implementation-artifacts/architecture.md` | Code + tests + product docs. Do not modify planning artifacts. |
| **F5 — Iteration** | Artifacts affected by the scope of the change | Updated docs (PRD, architecture, UX, epics as needed) |

Read 1–3 files inline. If you need 4 or more, propose a plan to `{usuario}` before reading.

---

## APPROVAL GATES

**After ANY planning phase (Medium or Large), pausing to request approval before writing code preserves traceability because gates exist to verify state before irreversible changes. Skipping the gate breaks this audit trail — which means the next session won't know this phase was approved, and assumptions replace verified state.**

**Medium tasks** — present before executing:
```markdown
## Plan Resumido

**Objetivo**: [descripción en 1 línea]

**Archivos a modificar**:
- `ruta/archivo` — [qué cambia]

**Estrategia de tests**: [cómo verificarás]

**Riesgos**: [si los hay]

¿Aprobamos para proceder?
```

**BMAD phase change (Large)** — present on completing each phase (see PHASE CHANGE below for the full structured message).

**`{usuario}` response**:
- ✅ "Sí / De acuerdo / Aprobado / Go ahead" → proceed
- ❌ "No / Espera / Cambia X" → revise plan, present again
- ⏸️ No response → DO NOT proceed. Wait.

---

## RED FLAGS (transversal)

Observable signals that the orchestrator is going off the rails. Each signal indicates a failure mode that corrupts state or skips validation — continuing without correction means the error compounds across phases. F0-specific red flags live in `sgen-orchestrator-f0-foundation`.

- **SESSION START completed too fast**: if it finished without showing the sgen-state.js output and the Engram load result, a step was skipped — which means the dispatch decision is based on incomplete state and may route to the wrong phase.
- **Phase skill not invoked after dispatch**: if SESSION START step 9 did not invoke the `sgen-orchestrator-f{N}-{name}` skill matching the active phase, the orchestrator is operating without phase-specific protocols — which produces inconsistent behavior because generic or outdated rules replace the authoritative phase protocol.
- **Files read between SESSION START and dispatch**: between step 3 (script run) and step 9 (dispatch to phase skill), reading files under `docs/project/`, `_bmad-output/planning-artifacts/`, or `_bmad-output/implementation-artifacts/` introduces race conditions because the script already provided every state field needed. This is invariably either an Artifact Frontmatter Sync that ignored its phase guard, or a phase skill being applied prematurely — which means state decisions mix stale disk reads with fresh script output.
- **Phase advanced without a gate message**: if the phase changed without the `📋 FASE {N} COMPLETADA` block appearing, the gate did not execute correctly — which leaves Engram state potentially wrong because the seal was not verified or saved, which means future sessions cannot confirm this phase was approved.
- **Skill invoked without a visible pre-flight**: if a BMAD skill activated without the Gate Pre-Flight Protocol result appearing, prerequisites were not verified — which risks running a phase with missing Engram keys or stale disk state that the pre-flight would have caught.
- **Engram and disk contradict without a warning**: if `session/estado` points to a different phase than the artifacts on disk and the orchestrator did not report it to `{usuario}`, the state is corrupt — which leads to wrong phase routing and lost work because the orchestrator and the disk no longer agree on what has been done.
- **Incomplete result contract**: if a sub-agent response is missing any of the six required fields, it is not a valid phase result because the orchestrator cannot assess success, failure, or blockers without all fields. Advancing anyway means risks and blockers become invisible.
- **`skill_resolution: none` ignored**: if the field returned `none` and the orchestrator did not re-read the registry before the next delegation, project rules are not reaching sub-agents — which causes subsequent delegations to run without project standards and produce inconsistent output.

---

## Reference Files

| File | Load When | Content |
|---|---|---|
| `references/session-start-and-pre-flight.md` | SESSION START step 1 | Session initialization, state detection, pre-flight checks |
| `references/engram-protocol.md` | Before any Engram save | Topic keys, save conventions |
| `references/bmad-engram-templates.md` | Before any Engram save | All `mem_save` templates by phase (F0–F5), gate record pattern, project state patterns, special patterns (read-merge-write, distillation) |
| `references/phase-change-template.md` | Presenting phase change | Message template, dual save instructions |
| `references/skill-resolver.md` | Before sub-agent delegation | Compact rules, project context, resolution feedback |
| `references/size-classification.md` | Evaluating user requests | Size classification table, task delegation decision tree |
| `references/recovery-rule.md` | Recovering lost state | 4-level recovery hierarchy |

For detailed protocols, see the reference files above.

## SESSION START Checkpoints

After each critical step, the orchestrator auto-verifies its progress. If a check fails, the prescribed fallback runs immediately.

| Step | What is verified | Severity | Fallback |
|---|---|---|---|
| 3 — sgen-state.js | `{disk_state}` valid JSON with required fields | BLOCK | STOP, report failure |
| 4 — Engram load | Engram tools executed without error | WARN | Continue with caution |
| 5 — Skill registry | Compact Rules cached, trigger table loaded | WARN | Retry from `.atl/skill-registry.md` |
| 9 — Dispatch | Exactly 1 phase skill invoked, matches `{phase}` | BLOCK | STOP, report dispatch error |
| Pre-flight | `skill_resolution` ≠ `none`, artifact exists | BLOCK/WARN | Re-read registry or block |
| Post-save | Saved key retrievable via `mem_search` | WARN | Warning only (indexing delay) |

For detailed checkpoint procedures, see [session-start-and-pre-flight.md](references/session-start-and-pre-flight.md).
