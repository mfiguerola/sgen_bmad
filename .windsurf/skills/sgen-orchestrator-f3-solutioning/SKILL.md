---
name: sgen-orchestrator-f3-solutioning
description: 'Internal phase skill — F3 Solutioning. Invoked by sgen-orchestrator when the active phase is F3 (architecture, epics, sprint plan). Contains routing for architecture/epics/sprint skills, readiness check, and Gate 3 verification protocol. Do not invoke directly — entry point is sgen-orchestrator.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

# SGEN Orchestrator — F3 Solutioning Phase

Phase-specific protocols for **F3 — Solutioning**. Loaded into context only when the active phase is F3. Persona: **Winston** (architect).

The core orchestrator is responsible for SESSION START, dispatch, transversal contracts. This skill assumes the core is loaded.

**Pre-flight inheritance**: F3 entry requires Gate 2 sealed. Specific F3 sub-skills have additional pre-flights (see below) — core's GATE PRE-FLIGHT verifies them before each invocation.

## When to Use

Invoke this skill when the active phase is **F3 — Solutioning** (architecture, epics, sprint plan).

---

## CONTEXT ECONOMY

Allowed reads in F3:
- `_bmad-output/planning-artifacts/prd.md`
- `_bmad-output/implementation-artifacts/ux-design.md` (only if F2b was executed)

Do NOT load: context docs, F1 research artifacts, code, F4 artifacts.

---

## ROUTING — Skills available in F3

Persona Winston leads. Activate by invoking the corresponding skill.

| Skill | Recommended model | Pre-flight required | Output |
|---|---|---|---|
| `bmad-agent-architect` | — | Gate 2 sealed | Persona activation |
| `bmad-create-architecture` | Smartest — Opus Thinking / Gemini Ultra | Gate 2 sealed (`bmad/phase-2/prd`) + `prd.md` on disk | `_bmad-output/implementation-artifacts/architecture.md` |
| `bmad-create-epics-and-stories` | High reasoning — GPT High / O-Series | `bmad/phase-3/architecture/*` (any entry) + `architecture.md` on disk | `_bmad-output/implementation-artifacts/epics-and-stories.md` |
| `bmad-sprint-planning` | High reasoning — GPT High / O-Series | `bmad/phase-3/epics` + `epics-and-stories.md` on disk | `_bmad-output/implementation-artifacts/sprint-plan.md` |
| `bmad-check-implementation-readiness` | High reasoning — GPT High / O-Series | All three above complete | Readiness report (Gate 3) |

**Mandatory sequence**: architecture → epics-and-stories → sprint-planning → readiness check. Do NOT reorder. Each skill depends on the previous artifact.

---

## SAVING F3 ARTIFACTS

Apply `bmad-distillator` before saving large artifacts to Engram. The disk file stays intact, Engram stores the compressed version.

**Architecture** (per component, after `bmad-create-architecture` completes):
```
mem_save(
  title: "Architecture decision: {componente}",
  topic_key: "bmad/phase-3/architecture/{componente}",
  type: "architecture",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. {componente} architecture decision.
  Decisión: [resumen].
  Justificación: [breve].
  Trade-offs aceptados: [bullets].
  Fecha: {fecha ISO 8601}."
)
```

**Epics & stories** (after `bmad-create-epics-and-stories`):
```
mem_save(
  title: "Epics & stories completed: {proyecto}",
  topic_key: "bmad/phase-3/epics",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Epics y stories generados.
  Artefacto: _bmad-output/implementation-artifacts/epics-and-stories.md.
  Epics: [count]. Stories totales: [count].
  Fecha: {fecha ISO 8601}."
)
```

**Sprint plan** (after `bmad-sprint-planning`):
```
mem_save(
  title: "Sprint plan completed: {proyecto}",
  topic_key: "bmad/phase-3/sprint-plan",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Sprint plan definido.
  Artefacto: _bmad-output/implementation-artifacts/sprint-plan.md.
  Sprints: [count]. Story 1 del sprint 1: {story-id}.
  Fecha: {fecha ISO 8601}."
)
```

---

## Gate 3

Verification criteria:
- ✅ `bmad-check-implementation-readiness` passes without gaps
- ✅ Architecture covers all PRD requirements
- ✅ UX covers all user journeys (if F2b was executed)
- ✅ All epics have stories with acceptance criteria

**`bmad-check-implementation-readiness` is the formal gate-keeper.** If it reports gaps, do NOT advance to F4 — fix gaps in the corresponding artifact (architecture, epics, sprint) and re-run the check.

**On Gate 3 passing**, apply the Gate Record Pattern (defined in core) with:
- `gate_title`: `"Gate 3 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-3/readiness-check"`
- `gate_details`: `"bmad-check-implementation-readiness superado sin gaps. Arquitectura cubre todos los requisitos del PRD: [sí/no — detalle]. UX cubre todos los user journeys (si aplica): [sí/no/no aplica]. Todos los epics tienen historias con criterios de aceptación: [sí/no — detalle]."`

After saving, present the PHASE CHANGE message (defined in core) to advance to F4.

---

## Anti-Patterns

- Reordering the sequence (e.g., creating epics before architecture) — each step depends on the previous artifact.
- Treating `bmad-check-implementation-readiness` as optional — it is the formal Gate 3 keeper, not a sanity check.
- Re-loading PRD content from disk when the distilled version is in Engram — defeats context economy.
- Saving each architecture component as the same `topic_key` — they overwrite. Use the `{componente}` suffix per the topic key table in core.
