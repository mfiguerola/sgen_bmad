---
name: sgen-orchestrator-f0-foundation
description: 'Trigger: internal F0 foundation phase only when Gate 0 is unsealed and sgen-orchestrator must audit, validate, or elicit the 12 context docs from deterministic disk state. Do not invoke directly.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

## Activation Contract

Phase protocols for **F0 — Foundation**. Load only when core routes here and **Gate 0 is not sealed**. Persona: **Mary**.

| Rule | Contract |
|---|---|
| Activation | Activate only when the active phase is **F0** and **Gate 0 is unsealed**. |
| Entry point | Use `sgen-orchestrator` as the only public entry point. |
| State source | Treat `{disk_state}` and `{f0_docs}` as the authoritative disk-derived state for F0 routing. |
| Scope | Handle only F0 audit, validation, elicitation, and Gate 0 sealing. |
| Context owner | Assume core already loaded SESSION START, execution mode, Engram protocol, and transversal contracts. |

## Hard Rules

| Rule | Imperative |
|---|---|
| F0 READ PROHIBITION | Do **not** read files under `docs/project/project-context-docs/` unless `{usuario}` explicitly requests it or you are writing that exact section and need local placement context. |
| Single source of truth | Derive existence, completion, `next_required`, checklist counts, and unreplaced blocks from `{f0_docs}[{doc-slug}]`, not from manual file reads. |
| One question at a time | Ask one F0 question, then wait. Never batch multiple F0 questions in one message. |
| Deterministic derivation | Derive `{selected_doc_slug}`, `{selected_doc}`, and `{selected_next_required}` from the canonical walk before naming any doc or section. |
| Pre-response verification | Verify doc slug, section number, and heading against those bindings before replying. |
| Recovery discipline | Do **not** re-run `sgen-state.js` mid-session, do **not** use Engram to choose the current doc, and do **not** recover by manual counting or freehand guesses. |
| Prime directive | Elicit content from `{usuario}`. Do not fill, infer, or assume section content. |
| Reference loading | Before executing audit, validation, elicitation, or Gate 0 sealing, load the relevant F0 reference file listed in `## References`. |

## Decision Gates

### Session-start routing gate

Execute the F0 SESSION START EXTENSION first and only then branch:

| Branch | Trigger | Mandatory route |
|---|---|---|
| **DOC EN PROGRESO** | `exists: true && complete: false && next_required.index > 1` | Skip audit. Resume elicitation from `{selected_next_required}.heading`. |
| **DOC FRESCO** | `exists: true && complete: false && next_required.index === 1` | Run the F0 Validation Audit. |
| **OPTIONAL / RECOMMENDED ONLY** | `complete: false && next_required: null` across incomplete docs | Run the F0 Validation Audit for decision handling. |

### Gate 0

Seal Gate 0 only when all conditions hold:

| Check | Requirement |
|---|---|
| Presence | The 12 context docs exist in `docs/project/project-context-docs/`. |
| Content quality | Required sections contain substantial content and no template placeholders such as `[TBD]`, `{placeholder}`, or `_pendiente_`. |
| Required sections | Every required section is filled. |
| Optional / recommended | Every optional and recommended section is either filled or explicitly skipped by `{usuario}` and saved to Engram. |

On pass, save all 12 `checklist-complete` flags, then save the structured `foundation` entry, then present the core PHASE CHANGE message for **F0 → F1**.

## Execution Steps

1. Confirm F0 activation and that Gate 0 is still unsealed.
2. Bind `{f0_docs}` from `{disk_state}.phases.F0.docs` once and treat it as the F0 disk source of truth.
3. Walk `{f0_docs}` in canonical order and derive `{selected_doc_slug}`, `{selected_doc}`, and `{selected_next_required}` before producing any diagnosis.
4. If a doc in progress exists, resume elicitation directly from `{selected_next_required}.heading`.
5. If routing selects audit, run the F0 Validation Audit using cached Engram sets only; do not read the context docs manually.
6. If required findings exist, route to the first pending doc and continue from its deterministic `next_required` cursor.
7. If optional or recommended items need a decision, run the F0 Document Validation Protocol one section at a time.
8. On `lo añadimos`, hand off to the F0 Elicitation Protocol.
9. On skip or defer decisions, apply read-merge-write to the corresponding Engram topic instead of overwriting existing content.
10. After each confirmed elicited answer, save `elicitation-progress` immediately.
11. Re-run the deterministic checks from `{f0_docs}` before claiming completion.
12. Seal Gate 0 only after disk-backed verification passes.

## Output Contract

Return a result compatible with the core orchestrator contract:

- `status`: `completed` | `blocked` | `partial`
- `executive_summary`: 2–4 sentences
- `artifacts`: produced or updated artifacts with file paths or Engram topic keys
- `next_recommended`: next phase or exact next action
- `risks`: blockers, open questions, or warnings; empty if none
- `skill_resolution`: `injected` | `fallback-registry` | `fallback-path` | `none`

Also include this F0-specific status block:

```markdown
## F0 Status
- Route: `{resume-elicitation | audit | validation | gate-0-ready | gate-0-blocked}`
- Selected doc: `{selected_doc_slug}`
- Selected section: `§{selected_next_required.index} — {selected_next_required.heading}`
- Source of truth: `{disk_state} / {f0_docs}`
- Blocking reason: `{none | exact blocker}`
- Next action: `{single exact next step}`
```

When asking `{usuario}` something, ask exactly one question and stop.

## References

| Path | Purpose |
|---|---|
| `references/f0-rationalizations-red-flags.md` | Enforce critical rationalizations and protocol violation signals. |
| `references/f0-protocol-details.md` | Detailed routing, canonical walk, audit flow, validation flow, and elicitation flow. |
| `../sgen-orchestrator/references/bmad-engram-templates.md#checklist-complete` | Save per-doc completion flags. |
| `../sgen-orchestrator/references/bmad-engram-templates.md#skipped-sections` | Save skipped optional/recommended decisions via read-merge-write. |
| `../sgen-orchestrator/references/bmad-engram-templates.md#read-merge-write` | Preserve prior Engram state when appending decisions or progress. |
| `../sgen-orchestrator/references/bmad-engram-templates.md#elicitation-progress` | Save per-section elicitation continuity. |
| `../sgen-orchestrator/references/bmad-engram-templates.md#foundation` | Save the structured foundation entry after Gate 0 passes. |
