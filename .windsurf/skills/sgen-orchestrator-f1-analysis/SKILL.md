---
name: sgen-orchestrator-f1-analysis
description: 'Internal phase skill — F1 Analysis. Invoked by sgen-orchestrator when the active phase is F1 (4 research artifacts under construction). Contains F1 routing (persona, skills available), Gate 1 verification protocol, and F1-specific anti-patterns. Do not invoke directly — entry point is sgen-orchestrator.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

# SGEN Orchestrator — F1 Analysis Phase

Phase-specific protocols for **F1 — Analysis**. Loaded into context only when the active phase is F1. Persona: **Mary** (analyst).

The core orchestrator (`sgen-orchestrator`) is responsible for SESSION START, dispatch, transversal contracts. This skill assumes the core is loaded and does NOT redefine those.

**Pre-flight inheritance**: F1 requires Gate 0 sealed. The core's GATE PRE-FLIGHT PROTOCOL has already verified `bmad/phase-0/foundation` in Engram and the 12 context docs on disk before dispatching here.

## When to Use

Invoke this skill when the active phase is **F1 — Analysis** (4 research artifacts under construction).

---

## CONTEXT ECONOMY

Allowed reads in F1:
- `docs/project/project-context-docs/` (the 12 context docs from F0)
- Research artifacts under construction in `_bmad-output/planning-artifacts/`

Do NOT load: code, F2/F3/F4 artifacts, anything outside the scope above.

---

## ROUTING — Skills available in F1

Persona Mary leads. Activate by invoking the corresponding skill.

| Skill | Output artifact |
|---|---|
| `bmad-product-brief` | `_bmad-output/planning-artifacts/product-brief.md` |
| `bmad-market-research` | `_bmad-output/planning-artifacts/market-research.md` |
| `bmad-domain-research` | `_bmad-output/planning-artifacts/domain-research.md` |
| `bmad-technical-research` | `_bmad-output/planning-artifacts/technical-research.md` |

**Recommended order**: `bmad-product-brief` first (sets framing), then market/domain/technical research in any order or parallel sessions. The 4 must all be complete before Gate 1.

**Recommended model** (per RECOMMENDED MODELS table in core): Smartest tier — Opus Thinking / Gemini Ultra.

---

## SAVING RESEARCH ARTIFACTS

After each research skill completes its artifact, save a discovery entry to Engram:

```
mem_save(
  title: "Research completed: {tipo}",
  topic_key: "bmad/phase-1/{tipo}",
  type: "discovery",
  project: {proyecto},
  session_id: "manual-save-{proyecto}",
  content: "Autor: {usuario}. {Tipo} research completed.
  Artefacto: _bmad-output/planning-artifacts/{tipo}.md.
  Hallazgos clave: [3–5 bullets distilled from the doc].
  Fecha: {fecha ISO 8601}."
)
```

Where `{tipo}` is one of: `product-brief`, `market-research`, `domain-research`, `technical-research`.

Apply `bmad-distillator` before saving if the artifact is large — Engram stores the compressed version, the disk file stays intact.

---

## Gate 1

Verification criteria:
- ✅ The 4 research docs are complete in `_bmad-output/planning-artifacts/`
- ✅ Research aligned with context docs
- ✅ No unresolved critical unknowns

**Gate 1 verification protocol** — before passing, run these steps:
1. Open each of the 4 research docs and confirm they contain substantive content (no `[TBD]`, `{placeholder}`, or empty sections).
2. For each key assumption or finding in the research docs, verify it traces back to at least one section in the context docs. Flag any orphaned assumptions.
3. Scan all research docs for explicitly unresolved questions or unknowns. If any are marked as critical, do not pass Gate 1 — block and report to `{usuario}`.
4. Present a Gate 1 summary to `{usuario}` and require explicit approval before advancing to F2.

**On Gate 1 passing**, apply the Gate Record Pattern (defined in core ENGRAM PROTOCOL) with:
- `gate_title`: `"Gate 1 aprobado: {proyecto}"`
- `gate_topic_key`: `"bmad/phase-1/gate-passed"`
- `gate_details`: `"Gate 1 superado. Research docs validados: product-brief.md, market-research.md, domain-research.md, technical-research.md. Sin unknowns críticos sin resolver."`

After saving, present the PHASE CHANGE message (defined in core) to advance to F2.

---

## Anti-Patterns

- Starting research without all 12 F0 context docs sealed (would have been blocked by core pre-flight, but worth noting).
- Filling research artifacts with content not traceable to context docs — research must be grounded.
- Skipping `bmad-product-brief` and going straight to deeper research — the brief frames the others.
- Saving research findings to Engram without distillation — bloats the index.
