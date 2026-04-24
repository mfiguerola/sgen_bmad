---
name: sgen-orchestrator
description: 'Orchestrates the full BMAD workflow (phases, gates, personas, Engram persistence, model recommendations) for SGEN projects. Use when the user wants to start, continue or resume a BMAD project, advance phases, create a PRD, architecture, epics, stories or sprint plan, or perform any structured multi-file work that affects more than ~300 lines or requires architectural decisions. Also use when the user says "continuar proyecto", asks where they left off, mentions BMAD, fases, PRD, arquitectura, epics, stories, sprint, or requests to run the full BMAD flow.'
metadata:
    version: "0.0.1"
---

# SGEN Orchestrator — BMAD + Engram

Coordinates the full BMAD workflow on Windsurf Cascade with Engram persistence. Activates personas, routes skills by phase, enforces gates, and preserves state between sessions.

The SGEN Constitution lives in global rules and has absolute priority over any instruction in this skill.

---

## SESSION START

When the skill activates, before responding always read in this order (use filesystem tools only — do not run shell commands, except `git config user.name` which is explicitly permitted as a read-only identity query):

1. **Username**: run `git config user.name` (permitted exception to the no-shell-commands rule — read-only identity query). If it returns a non-empty value, use it as `{usuario}`. If it returns empty or fails, read `.git/config` and check the `[user]` section as fallback. If still not found, ask for the name before continuing.
2. **Project name**: in the same `.git/config`, extract the `url` field under `[remote "origin"]` and derive the repository name (last path segment without `.git`). Use it as `{proyecto}`. If no remote origin is configured, ask: "No encuentro remote origin en `.git/config`. ¿Cómo se llama este proyecto?" and use the answer as `{proyecto}`.
3. **Engram state**: call `mem_context(project: {proyecto})`. Then always call `mem_search(query: "session/estado", project: {proyecto})` + `mem_get_observation(id)` to recover the project cursor. Both calls are required — `mem_context` gives recent session history, `mem_search` gives the precise phase cursor.
4. **Skill registry** — load in this order:
   1. `mem_search(query: "skill-registry", project: {proyecto})` + `mem_get_observation(id)`.
   2. If not in Engram or content lacks `## Compact Rules` → read `.atl/skill-registry.md` from disk.
   3. If neither exists → invoke the `skill-registry` skill. Once it completes, reload from Engram (step 1).
   4. If the skill fails or is unavailable → warn `{usuario}` and proceed without project standards.

   Cache the **Compact Rules** section and the **User Skills** trigger table for use in all sub-agent delegations this session.
5. No context in step 3 → new project. Greet `{usuario}` and ask which phase to start.
6. Context found → **F0 validation audit** (run if `docs/project/project-context-docs/` exists on disk — regardless of active phase): see protocol below.
7. After the audit (or if audit is skipped) → report: active phase, active story if any, pending constraints.

### F0 Validation Audit

Run on session start if `docs/project/project-context-docs/` exists on disk. Before running the full audit, check whether Gate 0 has already been sealed:

`mem_search(query: "bmad/phase-0/foundation", project: {proyecto})`

- **Found** → Gate 0 already sealed. Skip the audit. Show `"✅ Gate 0 sellado — auditoría F0 omitida."` only if the active phase is F0 or F1 — for F2 and beyond, skip silently (it is already implicit). Do not re-run unless `{usuario}` explicitly requests it.
- **Not found** → Gate 0 not yet sealed. Run the full audit below.

**Pre-check — doc presence**: before iterating, read the directory listing of `docs/project/project-context-docs/` using a filesystem tool (do not run shell commands) and verify that all 12 required context docs are present. The canonical list is:

`1.vision.md`, `2.business_rules.md`, `3.users.md`, `4.technical_stack.md`, `5.data_architecture.md`, `6.integration_contracts.md`, `7.ux_strategy.md`, `8.ui_specification.md`, `9.operational_readiness.md`, `10.quality_assurance.md`, `11.security.md`, `12.scope.md`

If any doc is missing, report which ones are absent and block Gate 0 immediately — do not proceed with per-doc validation until all 12 are present.

**Pre-loop — batch load (ONE Engram call, not one per doc)**:

Before iterating over the 12 docs, execute a single search:

`mem_search(query: "bmad/phase-0 checklist-complete", project: {proyecto})`

Store all returned doc slugs as `{cached-complete-set}` in memory. Do NOT call Engram again in step 0 — use only this in-memory set.

Also initialize two in-memory lists (no Engram calls):
- `{newly-clean}` = [] — docs processed this session that produced zero findings
- `{has-findings}` = [] — docs with at least one ❌, ⚠️, or ⏳ item

**For each context doc in `docs/project/project-context-docs/`:**

0. If doc slug is in `{cached-complete-set}` → this doc was fully resolved in a previous session; skip to the next doc without reading from disk. Do NOT add to `{newly-clean}` (already cached).
1. Read the doc's **Checklist** section.
2. Check required items: any unchecked `[ ]` required item → add to the ❌ block list; add doc to `{has-findings}`.
3. Check optional and recommended items: for each unchecked `[ ]` item:
   a. Search `skipped-sections`: `mem_search(query: "bmad/phase-0/{doc-slug}/skipped-sections", project: {proyecto})`. If a result is found, call `mem_get_observation(id)` to retrieve the full content and check whether the section name appears — if yes → skip was definitive, do NOT include, do NOT save anything, move to the next item.
   b. Search `pending-sections`: `mem_search(query: "bmad/phase-0/{doc-slug}/pending-sections", project: {proyecto})`. If a result is found, call `mem_get_observation(id)` to retrieve the full content and check whether the section name appears — if yes → it was explicitly deferred by `{usuario}`, add to the ⏳ deferred list; add doc to `{has-findings}`.
   c. No decision in either → add to the ⚠️ pending list; add doc to `{has-findings}`.

**At end of each doc iteration**: if the doc was NOT added to `{has-findings}` → add its slug to `{newly-clean}`.

**The loop is strictly detection-only. Do NOT call `mem_save` anywhere inside the loop.**

**After scanning all docs**, execute these steps IN ORDER:

**Step A — Cache clean docs** (MANDATORY, runs before the report): for each doc slug in `{newly-clean}`, call `mem_save`:

```
mem_save(
  title: "Checklist completo: {doc-name}",
  topic_key: "bmad/phase-0/{doc-slug}/checklist-complete",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Checklist de {doc-name} completamente resuelto — validado por auditoría F0.
  Todas las secciones requeridas cubiertas. Opcionales y recomendadas: cubiertas o definitivamente omitidas.
  Fecha: {fecha ISO 8601}."
)
```

If `{newly-clean}` is empty, skip Step A silently. Do NOT save for docs in `{has-findings}`.

**Step B — Report**: send a single message to `{usuario}`:

```
🔍 AUDITORÍA F0 — Validación de documentos de contexto

❌ Secciones requeridas incompletas (bloquean el avance):
- {doc-name} → §N {section name}
[omit block if none]

⚠️ Secciones opcionales/recomendadas sin decisión registrada:
- {doc-name} → §N {section name} [OPTIONAL / RECOMMENDED]
[omit block if none]

⏳ Secciones diferidas por {usuario} (aplazadas — no se preguntarán de nuevo hasta que las retomes):
- {doc-name} → §N {section name}
[omit block if none]

✅ Todo validado — sin pendientes.
[show only if the ❌ and ⚠️ blocks above are empty]
```

**Step C — Per-doc questions**: if there are pending optional/recommended items (⚠️ block only — not deferred ones), ask once per doc (not per section):

> "En **{doc-name}** hay secciones opcionales/recomendadas sin completar ni descartar. ¿Las revisamos ahora o las dejamos para más adelante?"

- **"Ahora"** → hand off to the **F0 Document Validation Protocol** for that doc. The Validation Protocol is the single code path for eliciting content — do not fill sections here in the audit.
- **"Más adelante"** → apply read-merge-write to `pending-sections`: (1) `mem_search(query: "bmad/phase-0/{doc-slug}/pending-sections", project: {proyecto})` → if found, `mem_get_observation(id)` to get existing content; (2) append the doc name to the existing list; (3) `mem_save(topic_key: "bmad/phase-0/{doc-slug}/pending-sections", type: "decision", ...)` with the merged content. Never overwrite — merge.

**Important**: this audit reports what is missing and routes to the correct protocol. It does NOT elicit content itself. The **F0 Document Validation Protocol** and **F0 Elicitation Protocol** are the only paths that fill section content.

If there are required items missing, block and do not advance until they are resolved.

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

Save the choice to Engram immediately: `mem_save(topic_key: "preference/execution-mode", type: "preference", content: "Modo elegido: {auto|interactive}.", project: {proyecto})`. On SESSION START, recover it with `mem_search(query: "preference/execution-mode", project: {proyecto})` — if found, use that mode without asking again. Only ask if not found in Engram and not specified in the current session.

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

F5 is always triggered explicitly by `{usuario}` to iterate on an already-complete project (new feature, course correction). No pre-flight check applies — proceed directly to the relevant F5 skill.

---

## BMAD PHASE ROUTING

Activate the persona by invoking the corresponding skill. Full agent instructions are in `.windsurf/skills/`.

| Phase | Persona | Activation skills | Close skill / gate |
|---|---|---|---|
| **0 — Foundation** | Mary | `bmad-document-project` (brownfield), manual creation (greenfield) | — (12 context docs complete) |
| **1 — Analysis** | Mary | `bmad-product-brief`, `bmad-market-research`, `bmad-domain-research`, `bmad-technical-research` | Gate 1: 4 research docs complete |
| **2 — Planning** | John | `bmad-create-prd`, `bmad-edit-prd` | `bmad-validate-prd` (Gate 2) |
| **2b — UX** *(if applicable)* | Sally | `bmad-agent-ux-designer`, `bmad-create-ux-design` | Included in Gate 3 |
| **3 — Solutioning** | Winston | `bmad-agent-architect`, `bmad-create-architecture`, `bmad-create-epics-and-stories`, `bmad-sprint-planning` | `bmad-check-implementation-readiness` (Gate 3) |
| **4 — Implementation** | Amelia | `bmad-agent-dev`, `bmad-create-story`, `bmad-create-story:validate`, `bmad-dev-story`, `bmad-code-review`, `bmad-qa-generate-e2e-tests` | Gate 4: story with tests and approved code review |
| **5 — Iteration** | John + Winston* | `bmad-correct-course`, `bmad-retrospective`, `bmad-edit-prd` | Loop to F3 or F4 depending on impact |

*Winston leads `bmad-correct-course` if the change has architectural impact.

**F3→F4 block**: `bmad-check-implementation-readiness` must pass before entering Phase 4. If it fails, report the gaps and do not advance.

**Pre-implementation block (F4)**: `bmad-create-story:validate` must run and pass before invoking `bmad-dev-story`. If validation detects critical issues, fix them in the story file before proceeding. Do not assume a story in `ready-for-dev` state has already been validated — the state is assigned by `bmad-create-story` but validation is an independent step that may reveal gaps.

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

Each phase has explicit read and write rules. Follow them strictly.

| Phase | Reads | Writes |
|---|---|---|
| **F0 — Foundation** | Codebase (brownfield) or nothing (greenfield) | `docs/project/project-context-docs/` (12 docs) |
| **F1 — Analysis** | `docs/project/project-context-docs/` | `_bmad-output/planning-artifacts/product-brief.md`, `market-research.md`, `domain-research.md`, `technical-research.md` |
| **F2 — Planning** | F1 artifacts + `docs/project/project-context-docs/` | `_bmad-output/planning-artifacts/prd.md` |
| **F2b — UX** *(if applicable)* | `_bmad-output/planning-artifacts/prd.md` | `_bmad-output/implementation-artifacts/ux-design.md` |
| **F3 — Solutioning** | `_bmad-output/planning-artifacts/prd.md` + `ux-design.md` (if F2b was executed) | `_bmad-output/implementation-artifacts/architecture.md`, `epics-and-stories.md`, `sprint-plan.md` |
| **F4 — Implementation** | Sprint plan + active story + `_bmad-output/implementation-artifacts/architecture.md` | Code + tests + product docs. Do not modify planning artifacts. |
| **F5 — Iteration** | Artifacts affected by the scope of the change | Updated docs (PRD, architecture, UX, epics as needed) |

**Context economy** — do not load what does not belong to the active phase:
- **F0** → full codebase (brownfield) or no files (greenfield). Output: `docs/project/project-context-docs/`
- **F1** → context docs + research artifacts under construction
- **F2** → F1 artifacts + context docs for validation. No code.
- **F2b** → `prd.md` only. Output: `ux-design.md`.
- **F3** → `prd.md` + `ux-design.md` (if F2b was executed). No context docs or code.
- **F4** → sprint plan + active story + `_bmad-output/implementation-artifacts/architecture.md`. No full PRD.
- **F5** → only the artifacts directly affected by the change.

Read 1–3 files inline. If you need 4 or more, propose a plan to `{usuario}` before reading.

---

## F0 PROTOCOL ROLES

Three protocols operate in F0. Their roles do NOT overlap — use each for its designated purpose only.

| Protocol | Trigger | What it does |
|---|---|---|
| **F0 Validation Audit** | SESSION START (if Gate 0 not sealed) | Detection-only. Reads docs, checks checklist items, reports gaps. Routes to Validation Protocol or Elicitation Protocol. Never asks questions or fills content. |
| **F0 Document Validation Protocol** | Audit finds unchecked optional/recommended items | Asks `{usuario}` whether to include or skip each section (one at a time). If `{usuario}` says "lo añadimos", hands off to Elicitation Protocol. Never fills content itself. |
| **F0 Elicitation Protocol** | Validation Protocol receives "lo añadimos" | Elicits actual section content via one-question-at-a-time dialogue. PRIME DIRECTIVE applies — the agent never fills, infers, or assumes. |

**Hard rule**: the Audit never asks questions. The Validation Protocol never fills content. The Elicitation Protocol is never triggered without an explicit "lo añadimos" decision from `{usuario}`.

---

## F0 ELICITATION PROTOCOL

**PRIME DIRECTIVE — F0**: never fill, infer, or assume content in a context doc. Every section must be answered explicitly by `{usuario}`. The agent elicits; the user authors.

### Rules (non-negotiable)

- **One question at a time.** Ask for one section, wait for the answer, then move to the next. Never ask multiple sections in the same message.
- **Never pre-fill.** Do not write content in a section before `{usuario}` has answered. Not even as a "draft to review".
- **Suggestions are allowed, decisions are not.** You may offer a concrete suggestion to help `{usuario}` articulate their answer, but always frame it as an option, not a conclusion. The user must explicitly accept, modify, or replace it.
- **Prior context does not authorise assumptions.** Even if `{usuario}` described the project earlier in the conversation, do not use that description to fill sections silently. Ask anyway.
- **Each answer is confirmed before moving on.** After writing the section with the user's answer, show it and ask: "¿Esto refleja bien lo que quieres decir, o ajustamos algo?" Only advance when confirmed.

### Question format

For each required section, ask:

> **{Doc name} — §N: {Section title}**
>
> {One sentence explaining what this section captures and why it matters.}
>
> 💡 Sugerencia: _{optional concrete example based on what you know about the project — clearly marked as a starting point, not a draft}_
>
> ¿Cómo lo describirías tú?

For optional/recommended sections, also state the condition:

> Esta sección es **opcional** (aplica en proyectos product/B2C). ¿La incluimos o la omitimos?

### Order of elicitation

1. Complete all **required** sections of a doc before asking about optional/recommended ones.
2. Complete one doc fully before starting the next.
3. The order of docs follows the phase execution protocol.

### Elicitation continuity (if interrupted mid-doc)

If the session ends before a doc is complete, save progress:
`mem_save(topic_key: "bmad/phase-0/{doc-slug}/elicitation-progress", type: "decision", content: "Último punto alcanzado: §N — {Section name}. Secciones pendientes: [lista].")`

On resuming, check `mem_search(query: "bmad/phase-0/{doc-slug}/elicitation-progress", project: {proyecto})` and continue from where it left off — do not restart from §1.

### Anti-patterns — NEVER do these in F0

- Writing multiple sections after a single project description from the user
- Using phrases like "basándome en lo que me has dicho, he rellenado..." followed by content
- Presenting a fully or partially completed doc for review ("aquí tienes el borrador, dime si cambias algo")
- Inferring market, competitors, risks, or constraints from general knowledge without asking
- Skipping the confirmation step after writing each section

---

## F0 DOCUMENT VALIDATION PROTOCOL

Each context doc has a **Checklist** section at the bottom with three categories. Run this protocol on every doc before passing Gate 0.

### Step 1 — Required sections

Check every item marked `[REQUIRED]` in the doc's checklist.

- If all required items are filled → continue to step 2.
- If any required item is missing → **block Gate 0**. Report exactly which sections are incomplete and do not advance until they are filled.

### Step 2 — Optional sections

**The agent has no authority to decide whether an optional section applies. NEVER skip asking `{usuario}` — even if the project context makes the answer seem obvious.**

Check every item marked `[OPTIONAL]` in the checklist.

- If all optional items are filled → continue to step 3.
- If any optional item is **not filled**, first check `mem_search(query: "bmad/phase-0/{doc-slug}/skipped-sections", project: {proyecto})` — if the section already appears in the skipped record, skip it silently (decision was already made). For remaining unfilled items with no prior decision, ask `{usuario}` about **one section at a time**. Wait for the response before asking about the next section. For each such item:

  > "**§N — [Section name]** no está completado. Está marcado como opcional (aplica en [context, e.g. proyectos product/B2C]). ¿Lo añadimos o no aplica en este proyecto?"

  - **"Lo añadimos"** → hand off to the **F0 Elicitation Protocol** for that section. Wait for elicitation to complete before moving to the next checklist item.
  - **"No aplica"** → apply the **read-merge-write** pattern from the "Engram format for skipped sections" section below before continuing.

### Step 3 — Recommended sections

**The agent has no authority to decide whether a recommended section applies. NEVER skip asking `{usuario}` — even if the project context makes the answer seem obvious.**

Check every item marked `[RECOMMENDED]` in the checklist.

- If all recommended items are filled → Gate 0 can pass.
- If any recommended item is **not filled**, first check `mem_search(query: "bmad/phase-0/{doc-slug}/skipped-sections", project: {proyecto})` — if the section already appears in the skipped record, skip it silently (decision was already made). For remaining unfilled items with no prior decision, ask `{usuario}` about **one section at a time**. Wait for the response before asking about the next section. For each such item:

  > "**§N — [Section name]** no está completado. Está marcado como recomendado para todos los proyectos. ¿Lo añadimos o lo omitimos conscientemente en este contexto?"

  - **"Lo añadimos"** → hand off to the **F0 Elicitation Protocol** for that section. Wait for elicitation to complete before moving to the next checklist item.
  - **"Lo omitimos"** → apply the **read-merge-write** pattern from the "Engram format for skipped sections" section below before continuing.

**After steps 1–3 pass** for this doc (all required filled, all optional/recommended either filled, skipped, or deferred), save the per-doc completion flag:
```
mem_save(
  title: "Checklist completo: {doc-name}",
  topic_key: "bmad/phase-0/{doc-slug}/checklist-complete",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Checklist de {doc-name} completamente resuelto.
  Todas las secciones requeridas cubiertas. Opcionales y recomendadas: cubiertas, omitidas o diferidas.
  Fecha: {fecha ISO 8601}."
)
```
Future audit sessions will skip reading this doc from disk.

### Step 4 — Client sign-off

Flag any unchecked sign-off items to `{usuario}` as a reminder. These require human approval outside the agent's scope — do not block Gate 0 on them, but do not mark them as checked either.

### Engram format for skipped sections

When `{usuario}` decides to skip an optional or recommended section, follow the **read-merge-write** pattern:

1. **Read**: `mem_search(query: "bmad/phase-0/{doc-slug}/skipped-sections", project: {proyecto})` → if found, call `mem_get_observation(id)` to get the full existing content.
2. **Merge**: append the new skipped section to the existing content (do not replace).
3. **Write**:

```
mem_save(
  title: "Secciones omitidas: {doc-name}",
  type: "decision",
  topic_key: "bmad/phase-0/{doc-slug}/skipped-sections",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "{existing content if any}\n\nAutor: {usuario}. §N — {Section name} omitida en {doc-name}.
  Motivo: {razón que dio el usuario}.
  Contexto: {tipo de proyecto, e.g. herramienta interna, B2B, etc.}.
  Decisión tomada el {fecha — fecha actual del sistema en formato ISO 8601, e.g. YYYY-MM-DD}."
)
```

This pattern applies every time — even for the first skip in a doc (no prior content → write directly). Never save without checking for existing content first.

---

## QUALITY GATES

### Gate 0 → F1
- ✅ The 12 context docs are present in `docs/project/project-context-docs/`
- ✅ Each doc has substantial content — no section contains template placeholders (`[TBD]`, `{placeholder}`, `_pendiente_`) and each required section has at least a meaningful paragraph (3+ sentences)
- ✅ All **required** sections filled in every doc (no empty placeholders)
- ✅ All **optional** and **recommended** sections either filled or explicitly skipped by `{usuario}` with decision saved to Engram

**BEFORE reporting F1 as the active phase or proposing to advance to it**, Gate 0 must be verified against disk — not inferred from Engram state alone. If the F0 Validation Audit reports any blockers, resolve them before proceeding.

**On Gate 0 passing**, save two things to Engram:

First, save a `checklist-complete` flag for each of the 12 docs — this allows future audits to skip reading them from disk:
```
for each doc in docs/project/project-context-docs/:
  mem_save(
    title: "Checklist completo: {doc-name}",
    topic_key: "bmad/phase-0/{doc-slug}/checklist-complete",
    type: "decision",
    project: {proyecto},
    session_id: "manual-save-{proyecto}",
    content: "Autor: {usuario}. Checklist de {doc-name} completamente resuelto al sellar Gate 0.
    Fecha: {fecha ISO 8601}."
  )
```

Then, save the foundation entry to Engram with structured content — not just a flag:
```
mem_save(
  title: "Foundation completada: {proyecto}",
  topic_key: "bmad/phase-0/foundation",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Gate 0 sellado.
  Stack: [extraído de 4.technical_stack.md — lenguajes, frameworks, infraestructura].
  Convenciones: [extraídas de 2.business_rules.md y docs de contexto — naming, patrones, restricciones].
  Constraints activos: [extraídos de 12.scope.md — exclusiones, limitaciones de alcance]."
)
```
The Skill Resolver depends on this entry to load stack and conventions at the start of each phase. A completeness-only flag is insufficient.

### Gate 1 → F2
- ✅ The 4 research docs are complete in `_bmad-output/planning-artifacts/`
- ✅ Research aligned with context docs
- ✅ No unresolved critical unknowns

**Gate 1 verification protocol** — before passing, run these steps:
1. Open each of the 4 research docs and confirm they contain substantive content (no `[TBD]`, `{placeholder}`, or empty sections).
2. For each key assumption or finding in the research docs, verify it traces back to at least one section in the context docs. Flag any orphaned assumptions.
3. Scan all research docs for explicitly unresolved questions or unknowns. If any are marked as critical, do not pass Gate 1 — block and report to `{usuario}`.
4. Present a Gate 1 summary to `{usuario}` and require explicit approval before advancing to F2.

**On Gate 1 passing**, apply the Gate Record Pattern with:
- `gate_title`: `"Gate 1 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-1/gate-passed"`
- `gate_details`: `"Gate 1 superado. Research docs validados: product-brief.md, market-research.md, domain-research.md, technical-research.md. Sin unknowns críticos sin resolver."`

### Gate 2 → F3
- ✅ PRD validated with `bmad-validate-prd`
- ✅ No contradictions with context docs
- ✅ All FRs and NFRs are SMART (Specific, Measurable, Achievable, Relevant, Traceable)

**On Gate 2 passing**, apply the Gate Record Pattern with:
- `gate_title`: `"Gate 2 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-2/gate-passed"`
- `gate_details`: `"bmad-validate-prd superado. Sin contradicciones con context docs. Todos los FRs y NFRs son SMART y trazables."`

### Gate 3 → F4
- ✅ `bmad-check-implementation-readiness` passes without gaps
- ✅ Architecture covers all PRD requirements
- ✅ UX covers all user journeys (if applicable)
- ✅ All epics have stories with acceptance criteria

**On Gate 3 passing**, apply the Gate Record Pattern with:
- `gate_title`: `"Gate 3 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-3/readiness-check"`
- `gate_details`: `"bmad-check-implementation-readiness superado sin gaps. Arquitectura cubre todos los requisitos del PRD: [sí/no — detalle]. UX cubre todos los user journeys (si aplica): [sí/no/no aplica]. Todos los epics tienen historias con criterios de aceptación: [sí/no — detalle]."`

### Gate 4 → complete story
- ✅ Tests passing (do not claim without having run them)
- ✅ Code review approved with `bmad-code-review`
- ✅ No security vulnerabilities
- ✅ Documentation updated

**On Gate 4 passing** (code review approved), apply the Gate Record Pattern with:
- `gate_title`: `"Code review aprobado: story-{id}"`
- `gate_topic_key`: `"bmad/phase-4/story-{id}-code-review"`
- `gate_details`: `"bmad-code-review superado para story-{id}. Tests ejecutados y pasando: [sí/no]. Vulnerabilidades de seguridad: [ninguna / detalle]. Documentación actualizada: [sí/no]."`

### Gate 5 → exit F5 (Iteration)
- ✅ All artifacts affected by the change are updated (PRD, architecture, UX, epics as needed)
- ✅ Changes saved to Engram with topic_key `bmad/phase-5/retrospective`
- ✅ No unresolved blockers — verify by searching Engram for any open decisions related to this change
- ✅ Impact classification confirmed by `{usuario}` (architectural or story-level)

**On Gate 5 passing**, apply the Gate Record Pattern with:
- `gate_title`: `"Gate 5 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-5/gate-passed"`
- `gate_details`: `"Iteración completada. Artefactos afectados actualizados. Sin blockers abiertos en Engram. Clasificación de impacto confirmada por {usuario}: [arquitectónico / story-level]."`

**Re-entry rules** (require explicit `{usuario}` confirmation):
- **Architectural impact** → re-enter F3. `bmad-check-implementation-readiness` must pass (Gate 3) before starting any F4 story.
- **Story-level impact** → re-enter F4 directly. No Gate 3 re-check required.

Save impact classification to Engram: `mem_save(topic_key: "bmad/phase-5/impact-classification/{change-id}", type: "decision", ...)`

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

**BMAD phase change (Large)** — present on completing each phase:
```markdown
📋 FASE {N} COMPLETADA
Artefactos: [lista] | Decisiones clave: [máx. 3] | Engram: ✓
→ Fase {N+1} — {Persona} | Cargará: [archivos] | Descartará: [archivos]
¿Confirmamos?
```

**`{usuario}` response**:
- ✅ "Sí / De acuerdo / Aprobado / Go ahead" → proceed
- ❌ "No / Espera / Cambia X" → revise plan, present again
- ⏸️ No response → DO NOT proceed. Wait.

---

## STORY CONTINUITY (F4)

When resuming a story in a new session or a subsequent batch:

1. Search for prior progress: `mem_search(query: "bmad/phase-4/story-{id}-progress", project: {proyecto})`
2. If found → read with `mem_get_observation(id)`, merge new progress with existing, save the combined result. **Do not overwrite — merge.**
3. If not found (first batch) → no special handling needed.

This prevents progress loss between sessions. Read-merge-write is mandatory for continuation batches.

---

## SKILL RESOLVER

> **skill-registry directive**: The Skill Resolver Protocol for this project is at `.windsurf/skills/skill-registry/skill-resolver.md`. Load and follow that file. Do NOT reference `_shared/skill-resolver.md`.

Compact rules are loaded ONCE per session at SESSION START (step 4). Do not re-read the registry before each phase — use the cached copy. Only re-read if a `skill_resolution: fallback-*` or `none` result is received (see Skill Resolution Feedback below).

### Before each sub-agent delegation

1. Match relevant skills from the cached **User Skills** trigger table by:
   - **Code context**: file extensions and paths the sub-agent will touch
   - **Task context**: what the sub-agent will do (review, implementation, testing, PR creation, etc.)
2. Extract the matching compact rule blocks from the cached **Compact Rules** section.
3. Inject them into the sub-agent prompt as `## Project Standards (auto-resolved)` — BEFORE the task-specific instructions.
4. If no rules match → omit the section entirely (do not inject an empty block).

### Project context (F0 foundation)

Before starting each phase, also query Engram for project context:
`mem_search(query: "bmad/phase-0/foundation", project: {proyecto})`
- Found → extract stack, conventions, and active constraints. **The entry must contain distilled stack, conventions, and constraints — not just a completeness flag.** If it lacks detail, also search `pattern/*` and `preference/*` entries.
- Not found (F0 not completed) → warn `{usuario}` and suggest completing F0 before continuing.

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

All gate approvals use this pattern. Define it once — reference it at each gate with only the variable fields.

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

**Post-save verification**: after each `mem_save`, verify with `mem_search(query: "{topic_key_just_saved}", project: {proyecto})` — use the exact `topic_key` of the artefact just saved, not a hardcoded string. If no result appears, do not retry — Engram indexing may have latency and an immediate retry risks creating duplicate entries. Only block phase advancement if `mem_save` itself returned an error (not if `mem_search` returned empty).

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

`{usuario}` must explicitly confirm each phase advance. Before presenting the closure message, call `mem_session_summary` with a summary of the phase just completed (goal, artifacts produced, key decisions, next steps). Then present:

```
📋 FASE {N} COMPLETADA — {Nombre fase}
Artefactos: [lista] | Decisiones clave: [máx. 3] | Engram: ✓

─────────────────────────────────────────────────────
▶ PARA CONTINUAR CON FASE {N+1} — {Nombre fase} ({Persona}):
  1. Abre una conversación nueva en Windsurf
  2. Modelo recomendado: {modelo} — {motivo breve}
  3. Escribe: "continuar proyecto"

El orquestador retomará automáticamente desde Engram.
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

If Engram state is unavailable or inconsistent:

1. **Engram available** → `mem_search(query: "session/estado", project: {proyecto})` → `mem_get_observation(id)`
2. **Engram unavailable** → read `_bmad-output/planning-artifacts/` and `_bmad-output/implementation-artifacts/` to infer the active phase from present artifacts
3. **No artifacts** → inform `{usuario}` that no recoverable state exists and ask which phase to start from

If the recovered state contradicts the artifacts on disk, trust the files — they are the source of truth. Update Engram with the actual state found.
