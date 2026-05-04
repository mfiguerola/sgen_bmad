# Engram Protocol

> Load this when saving to Engram or sealing gates.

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
