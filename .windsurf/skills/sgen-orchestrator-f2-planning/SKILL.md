---
name: sgen-orchestrator-f2-planning
description: 'Internal phase skill — F2 Planning (and F2b UX bridge). Invoked by sgen-orchestrator when the active phase is F2. Contains routing for PRD creation/edit/validation, UX design bridge if applicable, and Gate 2 verification protocol. Do not invoke directly — entry point is sgen-orchestrator.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

# SGEN Orchestrator — F2 Planning Phase

Phase-specific protocols for **F2 — Planning** (PRD) and the optional **F2b — UX bridge**. Loaded into context only when the active phase is F2. Persona: **John** (PM) for F2; **Sally** (UX) for F2b.

The core orchestrator is responsible for SESSION START, dispatch, transversal contracts. This skill assumes the core is loaded.

**Pre-flight inheritance**: F2 requires Gate 1 sealed. Core has already verified `bmad/phase-1/{tipo}` (4 entries) in Engram and the 4 research docs on disk before dispatching here.

## When to Use

Invoke this skill when the active phase is **F2 — Planning** (PRD creation, edit, validation, and optional UX bridge).

---

## CONTEXT ECONOMY

Allowed reads in F2:
- F1 artifacts in `_bmad-output/planning-artifacts/` (the 4 research docs)
- `docs/project/project-context-docs/` (context docs for validation)

Do NOT load: code, F3 artifacts, F4 artifacts.

In F2b: only `prd.md`. Do NOT re-load research docs or context docs unless `bmad-create-ux-design` explicitly requires it.

---

## ROUTING — Skills available in F2

Persona John leads F2. Activate by invoking the corresponding skill.

| Skill | Recommended model | Output |
|---|---|---|
| `bmad-create-prd` | Smartest — Opus Thinking / Gemini Ultra | `_bmad-output/planning-artifacts/prd.md` |
| `bmad-edit-prd` | High reasoning — GPT High / O-Series | Updated `prd.md` |
| `bmad-validate-prd` | High reasoning — GPT High / O-Series | Validation report (Gate 2) |

**Recommended sequence**: `bmad-create-prd` → review → `bmad-edit-prd` if needed → `bmad-validate-prd` (Gate 2).

---

## F2b — UX bridge (optional, persona Sally)

Trigger: project has user-facing interfaces and the PRD identifies user journeys that benefit from UX design before architecture.

**Pre-flight (F2b)**: requires `bmad/phase-2/prd` sealed in Engram and `prd.md` on disk. Core's GATE PRE-FLIGHT verifies this before invoking F2b skills.

| Skill | Recommended model | Output |
|---|---|---|
| `bmad-agent-ux-designer` | High reasoning — GPT High / O-Series | Persona activation |
| `bmad-create-ux-design` | High reasoning — GPT High / O-Series | `_bmad-output/implementation-artifacts/ux-design.md` |

After F2b completes, save:
```
mem_save(
  title: "UX design completed: {proyecto}",
  topic_key: "bmad/phase-3/ux-design",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. UX design completed.
  Artefacto: _bmad-output/implementation-artifacts/ux-design.md.
  User journeys cubiertos: [lista].
  Fecha: {fecha ISO 8601}."
)
```

UX validation is part of Gate 3, not Gate 2.

---

## SAVING PRD

After PRD creation/edit completes (and validation passes), save to Engram. Apply `bmad-distillator` first — Engram stores the compressed version, the disk file stays intact.

```
mem_save(
  title: "PRD aprobado: {proyecto}",
  topic_key: "bmad/phase-2/prd",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. PRD aprobado.
  Artefacto: _bmad-output/planning-artifacts/prd.md.
  FRs: [count]. NFRs: [count].
  Decisiones de scope clave: [3–5 bullets].
  Fecha: {fecha ISO 8601}."
)
```

---

## Gate 2

Verification criteria:
- ✅ PRD validated with `bmad-validate-prd`
- ✅ No contradictions with context docs
- ✅ All FRs and NFRs are SMART (Specific, Measurable, Achievable, Relevant, Traceable)

**On Gate 2 passing**, apply the Gate Record Pattern (defined in core) with:
- `gate_title`: `"Gate 2 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-2/gate-passed"`
- `gate_details`: `"bmad-validate-prd superado. Sin contradicciones con context docs. Todos los FRs y NFRs son SMART y trazables."`

After saving, present the PHASE CHANGE message (defined in core) to advance to F3.

---

## Anti-Patterns

- Writing FRs/NFRs that are not measurable (violates SMART) — `bmad-validate-prd` will block, but try to catch this earlier.
- Editing PRD after Gate 2 sealed without re-running `bmad-validate-prd` — corrupts gate state.
- Skipping the UX bridge when the PRD has user-facing journeys — leaves a gap that surfaces in F3 architecture.
- Saving raw PRD content to Engram without distillation — the disk file is the source of truth, Engram holds the compressed version.
