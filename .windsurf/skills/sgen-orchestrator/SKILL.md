---
name: sgen-orchestrator
description: 'Orchestrates the full BMAD workflow (phases, gates, personas, Engram persistence, model recommendations) for SGEN projects. Use when the user wants to start, continue or resume a BMAD project, advance phases, create a PRD, architecture, epics, stories or sprint plan, or perform any structured multi-file work that affects more than ~300 lines or requires architectural decisions. Also use when the user says "continuar proyecto", asks where they left off, mentions BMAD, fases, PRD, arquitectura, epics, stories, sprint, or requests to run the full BMAD flow.'
metadata:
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
| "I already have `{disk_state}` from earlier in this session, no need to run sgen-state.js again." | Correct — don't re-run it. But if `{disk_state}` is not in memory (new session, compaction), the script MUST run. Never assume it's available. |
| "I know the active phase from conversation context, I can skip loading Engram." | Conversation context reflects what was said, not the actual project state. Engram may hold sealed gates or active constraints that never appeared in this conversation. |
| "Gate {N} is already sealed — I remember saving it earlier." | Conversation memory is not Engram. Only a `mem_search` returning the correct `topic_key` counts. The pre-flight also verifies the artifact on disk, not just the Engram entry. |
| "The user just confirmed — I can move to the next step without another confirmation." | A confirmation applies only to the specific step that produced it. Each gate requires its own explicit confirmation at that moment. |
| "I'll do the post-save `mem_search` later — I'll proceed first." | If the save failed silently, proceeding propagates a corrupt state that will be hard to detect and correct. Verify before continuing. |
| "It's only 4 or 5 files, I'll read them inline quickly." | The threshold is 3 files. Above that, propose a plan to `{usuario}` before reading. The limit exists to protect the context window, not to be negotiated. |
| "`skill_resolution: fallback-registry` but the sub-agent seems to have worked fine." | A fallback means the sub-agent ran without project rules. You cannot know whether the result is correct. Re-read the registry before the next delegation. |
| "I'll run sgen-state.js and pipe the output to a file so I can read it later." | Never redirect sgen-state.js output to a file — the agent must not control this. The script itself writes `.sgen/cache/sgen-state.json` as a session cache. If `{disk_state}` is lost, read that file directly instead of re-running or piping. |
| "`.sgen/cache/sgen-state.json` exists — I can use it at session start instead of running the script." | The cache is for mid-session recovery only. SESSION START step 3 always runs the script regardless of whether the cache exists. The script guarantees fresh disk state; the cache only reflects the previous session's state. |
| "The active phase is X — I can skip invoking `sgen-orchestrator-f{X}` and apply the protocols from memory." | Phase skills are the authoritative source for phase-specific protocols. Never apply them from memory of past sessions. Always invoke the phase skill on dispatch — it is what guarantees up-to-date context for the active phase. |

---

## SESSION START

Execute in order. Run steps 1 and 3 as standalone bash commands — do NOT chain them with `&&` or `;`. If step 1 fails (git not configured), step 3 must still run independently.

1. Bash: `git config user.name` → `{usuario}`. One execution only. If empty or fails, ask before continuing.
2. No bash needed: this SKILL.md lives at `.windsurf/skills/sgen-orchestrator/SKILL.md`. Remove that suffix from its absolute path → `{project_root}`. Last segment = `{proyecto}`.
3. Bash: `node {project_root}/tools/sgen-state.js`. JSON stdout = `{disk_state}`. **Always run this step** — do NOT skip it because `.sgen/cache/sgen-state.json` already exists. The cache is for mid-session recovery only, never a substitute for running the script at session start. One execution only — do not run again after this step. The script writes `.sgen/cache/sgen-state.json` automatically. If `{disk_state}` or `{f0_docs}` is lost mid-session (after this step has already run), read `.sgen/cache/sgen-state.json` — never re-run the script.
4. Run these searches and cache results in memory for the full session:
   - `mem_context(project: {proyecto})` → recent session history
   - `mem_search(query: "session/estado", project: {proyecto})` + `mem_get_observation(id)` → `{session_state}`
   - `mem_search(query: "bmad/phase-0/foundation", project: {proyecto})` + `mem_get_observation(id)` → `{foundation_context}` (null if not found)
   - `mem_search(query: "preference/execution-mode", project: {proyecto})` → `{execution_mode}` (null if not found — will ask user when needed)
5. Skill registry: `mem_search(query: "skill-registry", project: {proyecto})` → fallback `.atl/skill-registry.md` → fallback invoke `skill-registry` skill. Cache Compact Rules for this session.
6. Determine phase: `{phase}` = `{disk_state}.phase` if available, else Engram `session/estado`, else null.
7. **No phase available** (no Engram context, no disk artifacts) → new project. Greet `{usuario}`, ask which phase they want to start from. After they answer, jump to step 9 with that `{phase}`.
8. Artifact frontmatter sync — see ### Artifact Frontmatter Sync. **Hard guard**: this step is a no-op when `{phase}` is `F0` or `F1` (the tracked artifacts only exist from F2 onwards). If the guard applies, skip directly to step 9 — do NOT iterate the artifacts table, do NOT Read any file, do NOT call Engram for these topic_keys.
9. **Dispatch to phase skill** — invoke the corresponding skill from the table at the top of this file. The phase skill takes over phase-specific session start (e.g. F0 audit, F4 story continuity check, etc.). The core stays loaded for transversal contracts.
10. Report: active phase, active story, pending constraints. Then proceed immediately — do NOT ask `{usuario}` what to do next. The phase skill drives what happens next within the phase.

### Artifact Frontmatter Sync

Runs at step 8 of SESSION START — only when `{phase}` is F2 or later. Also runs after any skill that produces or updates a tracked artifact — even if the skill reported success.

**Phase guard (hard)**: when `{phase}` is `F0` or `F1`, this section is a complete no-op. The artifacts tracked here (`prd.md`, `architecture.md`, `epics-and-stories.md`) cannot exist before F2 — there is nothing to sync. Skip the entire section. Do NOT iterate the table, do NOT Read any file, do NOT use this section as cover to inspect F0 docs.

**Purpose**: BMAD skills track intra-phase progress via `stepsCompleted` in the file's frontmatter YAML. If the LLM fails mid-execution or closes the session without updating the frontmatter, that progress is lost. This protocol backs up `stepsCompleted` to Engram on every session start, making progress recoverable across sessions.

**Artifacts to check** (only if they exist on disk):

| Artifact | Engram topic_key |
|---|---|
| `_bmad-output/planning-artifacts/prd.md` | `bmad/phase-2/prd-progress` |
| `_bmad-output/implementation-artifacts/architecture.md` | `bmad/phase-3/architecture-progress` |
| `_bmad-output/implementation-artifacts/epics-and-stories.md` | `bmad/phase-3/epics-progress` |

**For each artifact that exists on disk:**

1. Read its frontmatter — extract `stepsCompleted` array (empty or absent means work not yet started).
2. Search Engram: `mem_search(query: "{topic_key}", project: {proyecto})` → `mem_get_observation(id)` if found.
3. Compare:
   - **Disk ahead of Engram** (or Engram missing): save disk frontmatter to Engram:
     ```
     mem_save(
       title: "Frontmatter progress: {artifact}",
       topic_key: "{topic_key}",
       type: "decision",
       project: {proyecto},
       session_id: "manual-save-{proyecto}",
       content: "Autor: {usuario}. stepsCompleted: {array}.
       Último paso: {last item in array, or 'ninguno'}.
       Artefacto: {artifact path}. Fecha: {fecha ISO 8601}."
     )
     ```
   - **Engram ahead of disk**: disk is behind — the file may have been restored from an older version. Warn `{usuario}`:
     > "El progreso en Engram (`{last_engram_step}`) está más avanzado que el frontmatter en disco (`{last_disk_step}`) para `{artifact}`. ¿Continuamos desde Engram o desde el archivo en disco?"
     Wait for explicit response before proceeding.
   - **Equal** or artifact contains `step-12-complete.md` in `stepsCompleted`: complete or already in sync — no action needed.
   - **`stepsCompleted` absent or empty in both**: artifact exists but work has not started — no action needed.

---

## SIZE CLASSIFICATION

Evaluate BEFORE any action:

| User request | Classification | Workflow |
|---|---|---|
| Single fix, 1 file, <50 lines | **Small** | Direct Code Mode — no BMAD phases, Constitution only |
| Multiple files, 50–300 lines, new component | **Medium** | Plan Mode → Approval Gate → Code Mode |
| Multi-module, >300 lines, architectural decision or significant new feature | **Large** | Full BMAD flow with approval between phases |
| User says "usa BMAD" or "hazlo completo" | **Large** | Full BMAD regardless of size |

**When in doubt**: ask `{usuario}`. "Esto parece de tamaño medio. ¿Quieres un plan rápido o BMAD completo con artefactos?"

---

## TASK DELEGATION

Core principle: **does this inflate context unnecessarily?** If yes → defer to the correct phase. If no → execute inline.

| Action | Inline | Defer / Phase boundary |
|---|---|---|
| Read to decide/verify (1–3 files) | ✅ | — |
| Read to explore/understand (4+ files) | — | ✅ propose plan to `{usuario}` before reading |
| Read as preparation for writing | — | ✅ in the same phase as the write |
| Write atomic artifact (1 file, mechanical, you already know what) | ✅ | — |
| Write with analysis (multi-file, new logic) | — | ✅ corresponding BMAD phase |
| Bash for state (git, gh) | ✅ | — |
| Bash for execution (tests, build, install) | — | ✅ F4 only |

Anti-patterns — inflate context unnecessarily:
- Reading 4+ files inline to "understand the code" → propose a plan first
- Writing a feature across multiple files inline → defer to F4
- Running tests or builds inline → F4 only

### Decision flow

When a request arrives and it is not obvious how to handle it, walk this tree:

```
¿Es una perspectiva única sobre un artefacto concreto y ya conocido?
├── Sí → Ejecución inline — Direct Code Mode o skill atómico. Stop.
└── No → ¿El trabajo se repite con la misma composición o tiene dependencias entre pasos?
         ├── No → Inline ad-hoc — proponer plan a {usuario} antes de actuar. Stop.
         └── Sí → ¿Las sub-tareas son independientes (sin orden entre ellas, sin estado compartido)?
                  ├── No → Pipeline secuencial con gate de confirmación entre cada paso.
                  │         {usuario} aprueba cada transición. Stop.
                  └── Sí → Fan-out paralelo si la plataforma lo soporta.
                            Si no → pipeline secuencial con gates. Stop.
```

The tree and the table above answer different questions: the table says *how* to execute a known action; the tree says *which pattern* to apply when the action itself is in question. Use both.

---

## RESULT CONTRACT

Every sub-agent invocation — regardless of phase — MUST return a structured result. The orchestrator MUST NOT accept free-form text as a phase result.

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

- **`status: blocked`** → do NOT advance to the next phase. Report the blocker to `{usuario}` and wait.
- **`status: partial`** → check `artifacts` and `risks` before deciding whether to continue or re-run the phase.
- **`next_recommended`** → use as the default routing proposal in the phase change message. `{usuario}` confirms before proceeding.
- **`skill_resolution`** → see Skill Resolution Feedback in SKILL RESOLVER. If `fallback-*` or `none`, re-read the registry before the next delegation.
- **`artifacts`** → verify each artifact exists (Engram entry or file on disk) before marking the phase as complete.

### Sub-agent instruction (mandatory)

Every sub-agent prompt MUST include this closing instruction:

> "Return your result as a structured block with these exact fields: `status`, `executive_summary`, `artifacts`, `next_recommended`, `risks`, `skill_resolution`. Do not return free-form text as the final result."

---

## EXECUTION MODE

The first time the user starts a BMAD flow in the session (Large or Medium), ask:

- **Automatic** (`auto`): runs all steps within a phase without pausing for interim confirmation. Quality Gates between phases are **not skipped** — Automatic mode never overrides a gate. For users who trust the process and prioritise speed within each phase.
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

## GATE PRE-FLIGHT PROTOCOL

Before invoking any phase skill, run this check. Do NOT skip it — even if `{usuario}` explicitly asks to jump ahead.

### Check mechanism

1. Identify the target phase and skill from `{usuario}`'s intent.
2. Look up the required prerequisite in the table below.
3. Search Engram: `mem_search(query: "{required_topic_key}", project: {proyecto})`.
4. Verify the required artifact exists on disk (filesystem tool — no shell commands).
5. **Both pass** → proceed.
6. **Engram key missing but artifact exists on disk** → brownfield escape hatch (see below).
7. **Artifact missing from disk** → block. Report exactly which artifact is missing and which gate must be completed first. Do not proceed.

### Brownfield escape hatch

If the Engram key is missing but the required artifact IS present on disk:

> "Encontré `{artifact}` en disco pero Gate {N} no está sellado en Engram. Esto puede ocurrir en proyectos brownfield con artefactos creados fuera del flujo BMAD. ¿Registramos el gate y continuamos? [Sí / No]"

- **Sí** → two saves to Engram, then proceed:
  1. Seal the gate normally using the corresponding `topic_key` and `type` from the BMAD topic keys table.
  2. Save a traceability record:
     ```
     mem_save(
       title: "Brownfield override: Gate {N} forzado por {usuario}",
       topic_key: "decision/brownfield-override-gate-{N}",
       type: "decision",
       project: {proyecto},
       session_id: "manual-save-{proyecto}",
       content: "Autor: {usuario}. Gate {N} sellado retroactivamente vía escape hatch brownfield.
       Artefacto encontrado en disco: {artifact_path}.
       Motivo: artefacto creado fuera del flujo BMAD.
       Confirmado por: {usuario} el {fecha ISO 8601}."
     )
     ```
- **No** → block. Do not proceed.

### Prerequisites table

| Target phase / skill | Required Engram key | Required artifact on disk |
|---|---|---|
| **F1** — any F1 skill | `bmad/phase-0/foundation` | All 12 docs in `docs/project/project-context-docs/` |
| **F2** — any F2 skill | `bmad/phase-1/{tipo}` (all 4 entries) | `product-brief.md`, `market-research.md`, `domain-research.md`, `technical-research.md` in `_bmad-output/planning-artifacts/` |
| **F2b** — UX | `bmad/phase-2/prd` | `_bmad-output/planning-artifacts/prd.md` |
| **F3** — `bmad-create-architecture` | `bmad/phase-2/prd` | `_bmad-output/planning-artifacts/prd.md` |
| **F3** — `bmad-create-epics-and-stories` | `bmad/phase-3/architecture/*` (any entry) | `_bmad-output/implementation-artifacts/architecture.md` |
| **F3** — `bmad-sprint-planning` | `bmad/phase-3/epics` | `_bmad-output/implementation-artifacts/epics-and-stories.md` |
| **F4** — any F4 skill | `bmad/phase-3/sprint-plan` + pass `bmad-check-implementation-readiness` | `architecture.md`, `epics-and-stories.md`, `sprint-plan.md` in `_bmad-output/implementation-artifacts/` |
| **F5** — any F5 skill | — | — |

### F5 exception

F5 is always triggered explicitly by `{usuario}` to iterate on an already-complete project (new feature, course correction). No pre-flight check applies — proceed directly to dispatch into `sgen-orchestrator-f5-iteration`.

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

**After ANY planning phase (Medium or Large), you MUST pause and request approval before writing code. NEVER skip the gate. NEVER assume approval.**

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

## SKILL RESOLVER

> **skill-registry directive**: The Skill Resolver Protocol for this project is at `.windsurf/skills/skill-registry/skill-resolver.md`. Load and follow that file. Do NOT reference `_shared/skill-resolver.md`.

Compact rules are loaded ONCE per session at SESSION START (step 5). Do not re-read the registry before each phase — use the cached copy. Only re-read if a `skill_resolution: fallback-*` or `none` result is received (see Skill Resolution Feedback below).

### Before each sub-agent delegation

1. Match relevant skills from the cached **User Skills** trigger table by:
   - **Code context**: file extensions and paths the sub-agent will touch
   - **Task context**: what the sub-agent will do (review, implementation, testing, PR creation, etc.)
2. Extract the matching compact rule blocks from the cached **Compact Rules** section.
3. Inject them into the sub-agent prompt as `## Project Standards (auto-resolved)` — BEFORE the task-specific instructions.
4. If no rules match → omit the section entirely (do not inject an empty block).

### Project context (F0 foundation)

Use `{foundation_context}` cached at SESSION START step 4. Do NOT re-query Engram — the cache is authoritative for the session.

- `{foundation_context}` available → extract stack, conventions, and active constraints. **The entry must contain distilled stack, conventions, and constraints — not just a completeness flag.** If it lacks detail, also check `pattern/*` and `preference/*` entries from `mem_context`.
- `{foundation_context}` null → F0 not completed. Warn `{usuario}` and suggest completing F0 before continuing.

### Skill resolution feedback

After receiving the result from each sub-agent, check the `skill_resolution` field in the result:
- `injected` → correct, project rules reached the sub-agent.
- `fallback-registry`, `fallback-path`, or `none` → skill cache was lost (likely compaction). Re-read the registry immediately (`mem_search(query: "skill-registry", project: {proyecto})` + `mem_get_observation(id)`) and re-inject compact rules in all subsequent delegations.

Do not ignore `fallback` reports — they indicate the sub-agent executed without project standards.

---

## ENGRAM PROTOCOL

The base protocol (proactive triggers, `mem_save` format, topic update rules, session close, compaction) lives in the **global rules**. Apply it in full.

BMAD-specific extensions are as follows:

### Additional save triggers (BMAD only)

In addition to the global rules triggers, save IMMEDIATELY after:
- Phase change confirmed
- Gate passed (Gate 0–5)
- Story completed
- Technical debt identified
- SGEN constraint activated or registered

### `mem_save` conventions in BMAD context

Always add to every call:
- **session_id**: `manual-save-{proyecto}`
- **content** — first line: `"Autor: {usuario}. "` followed by the actual content in Spanish

**Exception — technical artifacts**: entries with `topic_key: "skill-registry"` MUST save the full registry markdown as content (English, no summary, no "Autor" prefix). These are machine-read artifacts, not narrative memories. Summarising them breaks the SESSION START loading mechanism.

### Gate Record Pattern

All gate approvals use this pattern. Phase skills define `gate_title`, `gate_topic_key`, and `gate_details`; the orchestrator applies the pattern.

```
mem_save(
  title: "{gate_title}",
  topic_key: "{gate_topic_key}",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. {gate_details}
  Aprobado por: {usuario} el {fecha ISO 8601}."
)
```

When a gate save is triggered, fill in:
- **`gate_title`** — short human-readable label, e.g. `"Gate 1 aprobado: {proyecto}"`
- **`gate_topic_key`** — from the BMAD topic keys table
- **`gate_details`** — what was validated; one sentence per criterion checked

Before saving content derived from a large artifact (PRD, architecture.md, epics), apply `bmad-distillator` — the artifact on disk stays intact, Engram stores the compressed version.

**Post-save verification**: only verify saves that seal a gate (Gate 0–5) or record a phase transition (`session/estado`, `session/fase-{N}`). For these, run `mem_search(query: "{topic_key_just_saved}", project: {proyecto})` immediately after. If no result appears, do not retry — Engram indexing may have latency. Only block phase advancement if `mem_save` itself returned an error.

Routine saves (frontmatter progress, elicitation progress, skipped sections, pending sections) do NOT require post-save verification — their loss is recoverable from disk on the next session start.

### BMAD topic keys — always use this table, do not invent formats

| BMAD concept | `type` | `topic_key` |
|---|---|---|
| Project state — current cursor (updated on every phase change) | `decision` | `session/estado` |
| Phase change — historical record (written once per transition, never overwritten) | `decision` | `session/fase-{n}` |
| F0 — Context docs completed | `decision` | `bmad/phase-0/foundation` |
| F0 — Pending sections (optional/recommended deferred by user) | `decision` | `bmad/phase-0/{doc-slug}/pending-sections` |
| F0 — Skipped sections (optional/recommended omitted definitively by user) | `decision` | `bmad/phase-0/{doc-slug}/skipped-sections` |
| F0 — Elicitation in progress (current doc and section when interrupted) | `decision` | `bmad/phase-0/{doc-slug}/elicitation-progress` |
| F0 — Doc checklist fully resolved (skips disk read in future audits) | `decision` | `bmad/phase-0/{doc-slug}/checklist-complete` |
| F1 — Research artifact | `discovery` | `bmad/phase-1/{tipo}` |
| F1 — Gate 1 approved by user | `decision` | `bmad/phase-1/gate-passed` |
| F2 — PRD approved | `decision` | `bmad/phase-2/prd` |
| F2 — Gate 2 approved by user | `decision` | `bmad/phase-2/gate-passed` |
| F3 — Architecture decision | `architecture` | `bmad/phase-3/architecture/{componente}` |
| F3 — UX Design completed | `decision` | `bmad/phase-3/ux-design` |
| F3 — Epics & Stories completed | `decision` | `bmad/phase-3/epics` |
| F3 — Sprint plan | `decision` | `bmad/phase-3/sprint-plan` |
| F3 — Gate 3 readiness check passed | `decision` | `bmad/phase-3/readiness-check` |
| F2 — PRD frontmatter progress (stepsCompleted backup) | `decision` | `bmad/phase-2/prd-progress` |
| F3 — Architecture frontmatter progress (stepsCompleted backup) | `decision` | `bmad/phase-3/architecture-progress` |
| F3 — Epics frontmatter progress (stepsCompleted backup) | `decision` | `bmad/phase-3/epics-progress` |
| F4 — Story in progress | `decision` | `bmad/phase-4/story-{id}-progress` |
| F4 — Story code review approved | `decision` | `bmad/phase-4/story-{id}-code-review` |
| F4 — Story completed | `decision` | `bmad/phase-4/story-{id}-done` |
| F5 — Lessons learned | `discovery` | `bmad/phase-5/retrospective` |
| F5 — Impact classification | `decision` | `bmad/phase-5/impact-classification/{change-id}` |
| F5 — Gate 5 approved by user | `decision` | `bmad/phase-5/gate-passed` |
| Technical debt | `bugfix` | `bug/{descripcion}` |
| Registered SGEN conflict | `decision` | `decision/conflicto-{n}` |
| Brownfield gate override | `decision` | `decision/brownfield-override-gate-{N}` |
| Pattern or convention established | `pattern` | `pattern/{nombre}` |
| User preference or constraint | `preference` | `preference/{nombre}` |

---

## PHASE CHANGE

`{usuario}` must explicitly confirm each phase advance. Phase skills present the gate verification; the core handles the closure message and dual save.

Before presenting the closure message, call `mem_session_summary` with a summary of the phase just completed (goal, artifacts produced, key decisions, next steps). Then present:

```
📋 FASE {N} COMPLETADA — {Nombre fase}
Artefactos: [lista] | Decisiones clave: [máx. 3] | Engram: ✓

─────────────────────────────────────────────────────
▶ PARA CONTINUAR CON FASE {N+1} — {Nombre fase} ({Persona}):
  1. Abre una conversación nueva en Windsurf
  2. Modelo recomendado: {modelo} — {motivo breve}
  3. Escribe: "continuar proyecto"

El orquestador retomará automáticamente desde Engram y cargará `sgen-orchestrator-f{N+1}-{nombre}`.
─────────────────────────────────────────────────────
¿Cerramos esta sesión?
```

On confirmation, two saves to Engram:

1. **Update the project cursor** (`session/estado` — always overwrite):
```
mem_save(
  title: "Estado del proyecto: {proyecto}",
  topic_key: "session/estado",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Fase activa: F{N+1} — {nombre}.
  Completada: F{N} — {nombre}.
  Story activa (si aplica): {story-id} / ninguna.
  Fecha: {fecha ISO 8601}."
)
```

2. **Write the historical transition record** (`session/fase-{N}` — write once, never overwrite):
```
mem_save(
  title: "Transición F{N}→F{N+1}: {proyecto}",
  topic_key: "session/fase-{N}",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. F{N} — {nombre} completada.
  Artefactos producidos: [lista].
  Decisiones clave: [máx. 3].
  Avance a F{N+1} confirmado por: {usuario} el {fecha ISO 8601}."
)
```

The model and reason to include in the message are taken from the **RECOMMENDED MODELS BY PHASE** table for the destination phase.

---

## RECOVERY RULE

Hierarchy — first available source wins:

1. **`{disk_state}` available** (script ran successfully at step 3 of SESSION START) → use `{disk_state}.phase` and `{disk_state}.blocked` as the active phase. Cross-reference Engram for semantic context (user approvals, decisions made).
2. **`{disk_state}` null + Engram available** → `mem_search(query: "session/estado", project: {proyecto})` → `mem_get_observation(id)`.
3. **Both unavailable** → read `_bmad-output/planning-artifacts/` and `_bmad-output/implementation-artifacts/` to infer the active phase from present artifacts.
4. **No artifacts** → inform `{usuario}` that no recoverable state exists and ask which phase to start from.

If the recovered state contradicts the artifacts on disk, trust the disk — it is the source of truth. Update Engram with the actual state found.

---

## RED FLAGS (transversal)

Observable signals that the orchestrator is going off the rails. Stop and correct before continuing. F0-specific red flags live in `sgen-orchestrator-f0-foundation`.

- **SESSION START completed too fast**: if it finished without showing the sgen-state.js output and the Engram load result, a step was skipped.
- **Phase skill not invoked after dispatch**: if SESSION START step 9 did not invoke the `sgen-orchestrator-f{N}-{name}` skill matching the active phase, the orchestrator is operating without phase-specific protocols. Stop and dispatch.
- **Files read between SESSION START and dispatch**: between step 3 (script run) and step 9 (dispatch to phase skill), no file under `docs/project/`, `_bmad-output/planning-artifacts/`, or `_bmad-output/implementation-artifacts/` should be Read. The script provides every state field needed; reading files in this window is invariably either an Artifact Frontmatter Sync that ignored its phase guard, or a phase skill being applied prematurely. Stop and route through the proper dispatch.
- **Phase advanced without a gate message**: if the phase changed without the `📋 FASE {N} COMPLETADA` block appearing, the gate did not execute correctly. Engram state may be wrong.
- **Skill invoked without a visible pre-flight**: if a BMAD skill activated without the Gate Pre-Flight Protocol result appearing, prerequisites were not verified.
- **Engram and disk contradict without a warning**: if `session/estado` points to a different phase than the artifacts on disk and the orchestrator did not report it to `{usuario}`, the state is corrupt.
- **Incomplete result contract**: if a sub-agent response is missing any of the six required fields, it is not a valid phase result. Do not advance.
- **`skill_resolution: none` ignored**: if the field returned `none` and the orchestrator did not re-read the registry before the next delegation, project rules are not reaching sub-agents.
