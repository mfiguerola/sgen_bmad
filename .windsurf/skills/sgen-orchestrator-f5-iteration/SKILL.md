---
name: sgen-orchestrator-f5-iteration
description: 'Internal phase skill — F5 Iteration. Invoked by sgen-orchestrator when the user explicitly enters F5 for course correction, retrospective, or PRD adjustments. Contains routing for iteration skills, impact classification, re-entry rules, and Gate 5 verification protocol. Do not invoke directly — entry point is sgen-orchestrator.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

# SGEN Orchestrator — F5 Iteration Phase

Phase-specific protocols for **F5 — Iteration**. Loaded into context only when the active phase is F5. Personas: **John** (PM) leads by default; **Winston** (architect) leads if the change has architectural impact.

The core orchestrator is responsible for SESSION START, dispatch, transversal contracts. This skill assumes the core is loaded.

**F5 entry exception**: F5 has NO pre-flight check. It is always triggered explicitly by `{usuario}` to iterate on an already-complete project. Core's GATE PRE-FLIGHT recognises the F5 exception row and dispatches here without verification.

## When to Use

Invoke this skill when the user explicitly enters **F5 — Iteration** for course correction, retrospective, or PRD adjustments.

---

## CONTEXT ECONOMY

Allowed reads in F5:
- Only the artifacts directly affected by the scope of the change.

If the change is story-level (small bug, minor scope tweak): load the affected story, the relevant epic, and the relevant section of architecture. Nothing else.

If the change is architectural (new module, technology shift): load the PRD, full architecture, full epics. Skip code unless verifying feasibility.

Do NOT pre-load every artifact "just in case". Scope determines reads.

---

## ROUTING — Skills available in F5

| Skill | Recommended model | When to use |
|---|---|---|
| `bmad-correct-course` (architectural impact) | Smartest — Opus Thinking / Gemini Ultra | Change crosses module boundaries or alters architecture |
| `bmad-correct-course` (minor impact) | High reasoning — GPT High / O-Series | Change is contained within a story or epic |
| `bmad-retrospective` | High reasoning — GPT High / O-Series | Post-sprint or post-release reflection |
| `bmad-edit-prd` | High reasoning — GPT High / O-Series | Update PRD with confirmed scope changes |

Persona ownership:
- **Winston** leads `bmad-correct-course` when the change has architectural impact.
- **John** leads `bmad-edit-prd`, `bmad-retrospective`, and `bmad-correct-course` (minor impact).

---

## IMPACT CLASSIFICATION

Before invoking any F5 skill, classify the change with `{usuario}`:

> "Esta iteración, ¿impacta a la arquitectura (nuevo módulo, cambio de tech, decisión cross-componente) o es story-level (ajuste contenido en una story o epic)?"

Save the classification immediately:
```
mem_save(
  title: "Impact classification: {change-id}",
  topic_key: "bmad/phase-5/impact-classification/{change-id}",
  type: "decision",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Iteración {change-id}.
  Clasificación: [arquitectónico / story-level].
  Motivo: [breve].
  Artefactos afectados previstos: [lista].
  Fecha: {fecha ISO 8601}."
)
```

The classification determines the **re-entry path** after F5 closes.

---

## RETROSPECTIVE OUTPUT

If `bmad-retrospective` runs, save lessons learned:
```
mem_save(
  title: "Retrospective: {sprint o release}",
  topic_key: "bmad/phase-5/retrospective",
  type: "discovery",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. Retrospective.
  What went well: [bullets].
  What didn't: [bullets].
  Actions: [bullets con owner si aplica].
  Fecha: {fecha ISO 8601}."
)
```

---

## Gate 5

Verification criteria:
- ✅ All artifacts affected by the change are updated (PRD, architecture, UX, epics as needed)
- ✅ Changes saved to Engram with topic_key `bmad/phase-5/retrospective` (if retrospective ran)
- ✅ No unresolved blockers — verify by searching Engram for any open decisions related to this change
- ✅ Impact classification confirmed by `{usuario}` (already saved at F5 entry)

**On Gate 5 passing**, apply the Gate Record Pattern (defined in core) with:
- `gate_title`: `"Gate 5 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-5/gate-passed"`
- `gate_details`: `"Iteración completada. Artefactos afectados actualizados. Sin blockers abiertos en Engram. Clasificación de impacto confirmada por {usuario}: [arquitectónico / story-level]."`

---

## RE-ENTRY RULES (require explicit `{usuario}` confirmation)

After Gate 5, the project re-enters a previous phase based on impact:

- **Architectural impact** → re-enter F3. `bmad-check-implementation-readiness` MUST pass (Gate 3) before starting any F4 story. The PHASE CHANGE message advances to F3.
- **Story-level impact** → re-enter F4 directly. No Gate 3 re-check required. The PHASE CHANGE message advances to F4.

Present the appropriate PHASE CHANGE message (defined in core) for the destination phase.

---

## Anti-Patterns

- Skipping the impact classification — it determines re-entry path; without it the next session starts blind.
- Pre-loading all project artifacts "just in case" — F5 is scope-driven, not full-context.
- Re-entering F4 directly when the change has architectural impact — must pass Gate 3 again.
- Treating F5 as "just edit some files" — every F5 cycle has its own Gate 5 with explicit `{usuario}` approval.
