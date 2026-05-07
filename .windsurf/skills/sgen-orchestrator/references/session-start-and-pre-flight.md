# Session Start and Pre-Flight Protocol

> Load this on SESSION START step 1.

## SESSION START

Execute in order. Run steps 1 and 3 as standalone bash commands — do NOT chain them with `&&` or `;`. If step 1 fails (git not configured), step 3 must still run independently.

1. Bash: `git config user.name` → `{usuario}`. One execution only. If empty or fails, ask before continuing.
2. No bash needed: this SKILL.md lives at `.windsurf/skills/sgen-orchestrator/SKILL.md`. Remove that suffix from its absolute path → `{project_root}`. Last segment = `{proyecto}`.
3. Bash: `node {project_root}/tools/sgen-state.js`. JSON stdout = `{script_ack}` only — it is an execution acknowledgement, NOT the full state payload. Expected shape: `{ ok: true, cache_path: ".../.sgen/cache/sgen-state.json" }`. This is the **only valid script path**. Never invent or execute `.sgen/scripts/sgen-state.js` or any other variant. **Always run this step** — do NOT skip it because `.sgen/cache/sgen-state.json` already exists. The cache is for mid-session recovery only, never a substitute for running the script at session start. One execution only — do not run again after this step.
4. Read `{script_ack}.cache_path` immediately and bind the parsed file contents as `{disk_state}`. From this point on, `{disk_state}` comes from `.sgen/cache/sgen-state.json`, NOT from stdout. Do not interpret routing from the script's stdout.

**Verification Step 1 — After sgen-state.js**:

| Check | What to verify | If fails |
|---|---|---|
| 1 | `{script_ack}` is valid JSON | STOP. Report "sgen-state.js did not return valid JSON acknowledgement" to `{usuario}`. |
| 2 | `{script_ack}.ok === true` and `{script_ack}.cache_path` is present | STOP. Report "sgen-state.js did not confirm cache generation" to `{usuario}`. |
| 3 | `{disk_state}` loaded successfully from `{script_ack}.cache_path` | STOP. Report "sgen-state.js cache file could not be read" to `{usuario}`. |
| 4 | `{disk_state}` contains `phase` and `phases.F0.docs` | STOP. Report "sgen-state cache missing required state fields" to `{usuario}`. |

5. **F0 hard binding before Engram**: if `{disk_state}.phase === "F0"`, derive and freeze the disk cursor immediately from `{disk_state}.phases.F0.docs` BEFORE any Engram lookup:
   - `{f0_docs}` = `{disk_state}.phases.F0.docs`
   - walk `{f0_docs}` in canonical order (`1.vision.md` → `12.scope.md`) using the same F0 selection rules
   - bind exactly one `{selected_doc_slug}` when the walk stops
   - bind `{selected_doc}` = `{f0_docs}[{selected_doc_slug}]`
   - bind `{selected_next_required}` = `{selected_doc}.next_required`
   - if these bindings cannot be derived, STOP and report that F0 disk state could not be resolved; do NOT fall back to Engram for routing
   - once bound, these values are the routing cursor for F0 for the rest of the session unless the user explicitly edits the docs on disk

6. Run these searches and cache results in memory for the full session:
   - `mem_context(project: {proyecto})` → recent session history
   - `mem_search(query: "session/estado", project: {proyecto})` + `mem_get_observation(id)` → `{session_state}`
   - `mem_search(query: "bmad/phase-0/foundation", project: {proyecto})` + `mem_get_observation(id)` → `{foundation_context}` (null if not found)
   - `mem_search(query: "preference/execution-mode", project: {proyecto})` → `{execution_mode}` (null if not found — will ask user when needed)

For F0, Engram is semantic context only. Engram entries (`session/estado`, `foundation_context`, `elicitation-progress`, skipped/pending sections) MUST NOT override, replace, or reinterpret `{selected_doc_slug}` or `{selected_next_required}` derived from disk.

**Verification Step 2 — After Engram load**:

| Check | What to verify | If fails |
|---|---|---|
| 1 | `mem_context(project: {proyecto})` executed without error | Log warning: "Engram context load failed — working with disk state only" |
| 2 | `mem_search(query: "session/estado", project: {proyecto})` executed | Log warning: "Engram search failed — session state may be unavailable" |

These checks verify execution, not results. A null result is valid (no prior state). Only tool errors trigger the fallback.

7. Skill registry: `mem_search(query: "skill-registry", project: {proyecto})` → fallback `.atl/skill-registry.md` → fallback invoke `skill-registry` skill. Cache Compact Rules for this session.

**Verification Step 3 — After Skill Registry load**:

| Check | What to verify | If fails |
|---|---|---|
| 1 | Compact Rules are cached in memory (not empty) | Retry loading from `.atl/skill-registry.md`. If still empty, invoke `skill-registry` skill. |
| 2 | User Skills trigger table has at least 1 entry | Retry loading from `.atl/skill-registry.md`. If still empty, invoke `skill-registry` skill. |

8. Determine phase: `{phase}` = `{disk_state}.phase` if available, else Engram `session/estado`, else null.
9. **No phase available** (no Engram context, no disk artifacts) → new project. Greet `{usuario}`, ask which phase they want to start from. After they answer, jump to step 11 with that `{phase}`.
10. Artifact frontmatter sync — see ### Artifact Frontmatter Sync. **Hard guard**: this step is a no-op when `{phase}` is `F0` or `F1` (the tracked artifacts only exist from F2 onwards). If the guard applies, skip directly to step 11 — do NOT iterate the artifacts table, do NOT Read any file, do NOT call Engram for these topic_keys.
11. **Dispatch to phase skill** — invoke the corresponding skill from the table at the top of this file. The phase skill takes over phase-specific session start (e.g. F0 audit, F4 story continuity check, etc.). The core stays loaded for transversal contracts. If `{phase} === "F0"`, pass `{f0_docs}`, `{selected_doc_slug}`, `{selected_doc}`, and `{selected_next_required}` forward as already-frozen disk bindings. The phase skill MUST reuse them and MUST NOT recompute routing from Engram.

**Hard gate — single script execution per session**: once SESSION START step 3 has produced `{script_ack}` and step 4 has loaded `{disk_state}`, do NOT run `sgen-state.js` again in this session. If the binding is lost, recover by reading `.sgen/cache/sgen-state.json`. Never re-run the script mid-session, and never run it a second time to "confirm" F0.

**Verification Step 4 — After Phase Skill Dispatch**:

| Check | What to verify | If fails |
|---|---|---|
| 1 | Exactly 1 phase skill was invoked in this step | STOP. Report "Dispatch error: no phase skill was invoked for active phase {phase}" to `{usuario}`. |
| 2 | The invoked skill name matches the dispatch table for `{phase}` | STOP. Report "Dispatch mismatch: invoked {skill_name} but active phase is {phase} ({expected_skill})" to `{usuario}`. |

The dispatch table is at the top of this skill (Active phase → Phase skill). Cross-reference the invoked skill against that table.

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

**Verification Step 5 — After Gate Pre-Flight**:

| Check | What to verify | If fails |
|---|---|---|
| 1 | `skill_resolution` in the sub-agent result is not `none` | Re-read skill registry (`mem_search` → `.atl/skill-registry.md` → `skill-registry` skill) before next dispatch. |
| 2 | The required artifact exists on disk (verify with filesystem tool) | Block. Report exactly which artifact is missing and which gate must be completed first. Do not proceed. |
