---
name: sgen-orchestrator-f4-implementation
description: 'Internal phase skill — F4 Implementation. Invoked by sgen-orchestrator when the active phase is F4 (story development, code review, tests). Contains routing for dev-story workflow, story validation, story continuity across sessions, and Gate 4 verification per story. Do not invoke directly — entry point is sgen-orchestrator.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

# SGEN Orchestrator — F4 Implementation Phase

Phase-specific protocols for **F4 — Implementation**. Loaded into context only when the active phase is F4. Persona: **Amelia** (developer).

The core orchestrator is responsible for SESSION START, dispatch, transversal contracts. This skill assumes the core is loaded.

**Pre-flight inheritance**: F4 entry requires Gate 3 sealed (`bmad/phase-3/sprint-plan` + `bmad-check-implementation-readiness` passed) plus `architecture.md`, `epics-and-stories.md`, `sprint-plan.md` on disk. Core's GATE PRE-FLIGHT verifies this before dispatching here.

## When to Use

Invoke this skill when the active phase is **F4 — Implementation** (story development, code review, tests).

---

## CONTEXT ECONOMY

Allowed reads in F4:
- Sprint plan
- The active story file
- `_bmad-output/implementation-artifacts/architecture.md`

Do NOT load: full PRD, full epics doc, F1 research, context docs. The PRD and epics are summarised in the sprint plan and story acceptance criteria — that is sufficient.

---

## ROUTING — Skills available in F4

Persona Amelia leads. Activate by invoking the corresponding skill.

| Skill | Recommended model | Output |
|---|---|---|
| `bmad-agent-dev` | — | Persona activation |
| `bmad-create-story` | Smartest — Opus Thinking / Gemini Ultra | Story file in `ready-for-dev` state |
| `bmad-create-story:validate` | Light — Flash / Haiku | Validation result on the story |
| `bmad-dev-story` | High reasoning — GPT High / O-Series | Code + tests for the story |
| `bmad-code-review` | High reasoning — GPT High / O-Series | Review report |
| `bmad-qa-generate-e2e-tests` | Code-capable — Kimi K2.5 / Codex / GPT-5.2 | E2E test files |

**Mandatory sequence per story**:
1. `bmad-create-story` → produces story file in `ready-for-dev` state.
2. `bmad-create-story:validate` → MUST run and pass before step 3. Do NOT assume `ready-for-dev` means validated — validation is a separate step that may reveal gaps.
3. `bmad-dev-story` → implementation. Reads tasks, writes code + unit tests.
4. `bmad-qa-generate-e2e-tests` → E2E coverage when applicable.
5. `bmad-code-review` → formal review. Must approve to seal Gate 4.

**Pre-implementation block**: if `bmad-create-story:validate` finds critical issues, fix them in the story file before proceeding to `bmad-dev-story`. Never run dev on an unvalidated story.

---

## STORY CONTINUITY

When resuming a story in a new session or a subsequent batch:

1. Search for prior progress: `mem_search(query: "bmad/phase-4/story-{id}-progress", project: {proyecto})`
2. If found → read with `mem_get_observation(id)`, merge new progress with existing, save the combined result. **Do not overwrite — merge.**
3. If not found (first batch) → no special handling needed.

Save format for in-progress story state:
```
mem_save(
  title: "Story en progreso: story-{id}",
  topic_key: "bmad/phase-4/story-{id}-progress",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Story-{id} en progreso.
  Tasks completados: [lista].
  Tasks pendientes: [lista].
  Archivos tocados: [lista].
  Bloqueos: [si los hay].
  Fecha: {fecha ISO 8601}."
)
```

Read-merge-write is mandatory for continuation batches. Overwriting loses prior progress.

---

## Gate 4

Verification criteria (per story, not per phase):
- ✅ Tests passing (do not claim without having run them)
- ✅ Code review approved with `bmad-code-review`
- ✅ No security vulnerabilities
- ✅ Documentation updated

**On Gate 4 passing** (code review approved), apply the Gate Record Pattern (defined in core) with:
- `gate_title`: `"Code review aprobado: story-{id}"`
- `gate_topic_key`: `"bmad/phase-4/story-{id}-code-review"`
- `gate_details`: `"bmad-code-review superado para story-{id}. Tests ejecutados y pasando: [sí/no]. Vulnerabilidades de seguridad: [ninguna / detalle]. Documentación actualizada: [sí/no]."`

Then save the story-done flag:
```
mem_save(
  title: "Story completada: story-{id}",
  topic_key: "bmad/phase-4/story-{id}-done",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Story-{id} completada.
  Tests pasando, code review aprobado.
  Fecha: {fecha ISO 8601}."
)
```

---

## ADVANCING OUT OF F4

F4 does NOT have a single phase exit gate — it has per-story gates. The phase advances to F5 only when:
- All stories in the active sprint plan are complete (each with its own Gate 4 sealed), OR
- `{usuario}` explicitly decides to enter F5 for course correction or retrospective.

When advancing, present the PHASE CHANGE message (defined in core) for F4 → F5.

---

## Anti-Patterns

- Running `bmad-dev-story` without first running `bmad-create-story:validate` — `ready-for-dev` is not the same as validated.
- Claiming tests pass without running them — Gate 4 explicitly forbids this.
- Loading the full PRD or full epics doc inline — sprint plan + story file have what F4 needs.
- Overwriting `bmad/phase-4/story-{id}-progress` instead of merging — loses prior session progress.
- Modifying planning artifacts (PRD, architecture, epics) from F4 — those changes belong in F5 course correction.
