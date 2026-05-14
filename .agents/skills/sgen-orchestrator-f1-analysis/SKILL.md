---
name: sgen-orchestrator-f1-analysis
description: "Trigger: active phase is F1 Analysis; enforce Gate 0 inheritance, context economy, four research artifacts, Engram distillation, Gate 1 verification, and F1 anti-pattern checks."
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

## Activation Contract

Load this only when the active phase is **F1 — Analysis**. Persona: **Mary**.

Assume the core orchestrator already handled SESSION START, dispatch, transversal contracts, and Gate Pre-Flight.

**Pre-flight inheritance is mandatory**: before this skill runs, Gate 0 must already be sealed in Engram as `bmad/phase-0/foundation`, and the 12 context docs from F0 must already exist on disk.

## Hard Rules

1. Stay inside F1 context economy.
2. Read only `docs/project/project-context-docs/` and research artifacts under construction in `_bmad-output/planning-artifacts/`.
3. Do NOT load code or F2/F3/F4 artifacts.
4. Produce and validate exactly these four F1 research artifacts before Gate 1 can pass: `product-brief.md`, `market-research.md`, `domain-research.md`, `technical-research.md`.
5. Ground research in the context docs; do not invent findings that cannot be traced back.
6. Save each completed research artifact to Engram using `../sgen-orchestrator/references/bmad-engram-templates.md#research-artifact`.
7. If an artifact is large, run `bmad-distillator` before saving to Engram; keep the disk artifact intact.
8. Do not pass Gate 1 if there are unresolved critical unknowns.

### Anti-patterns to reject

| Anti-pattern | Why it fails |
|---|---|
| Starting F1 without Gate 0 sealed and the 12 F0 docs present | F1 depends on the foundation already being verified. |
| Writing research not traceable to context docs | F1 research must stay grounded in F0 context. |
| Skipping `bmad-product-brief` and jumping straight to deep research | The brief sets the framing for the other artifacts. |
| Saving raw large artifacts to Engram without distillation | It bloats the index and wastes retrieval budget. |

## Decision Gates

### Research routing

| Skill | Output artifact |
|---|---|
| `bmad-product-brief` | `_bmad-output/planning-artifacts/product-brief.md` |
| `bmad-market-research` | `_bmad-output/planning-artifacts/market-research.md` |
| `bmad-domain-research` | `_bmad-output/planning-artifacts/domain-research.md` |
| `bmad-technical-research` | `_bmad-output/planning-artifacts/technical-research.md` |

Recommended order: run `bmad-product-brief` first, then market/domain/technical research in any order or parallel sessions. All four must be complete before Gate 1.

### Gate 1 pass criteria

| Check | Pass condition |
|---|---|
| Research completeness | The four research docs exist and contain substantive content |
| Traceability | Key assumptions/findings map back to the context docs |
| Critical unknowns | None remain unresolved |
| User approval | `{usuario}` explicitly approves advancing to F2 |

Recommended model tier for F1 research: Smartest — Opus Thinking / Gemini Ultra.

## Execution Steps

1. Confirm F1 was reached through the core orchestrator and Gate 0 inheritance is already satisfied.
2. Restrict reads to the 12 context docs plus F1 research artifacts under construction.
3. Route work through Mary using this artifact sequence: `bmad-product-brief` first, then `bmad-market-research`, `bmad-domain-research`, and `bmad-technical-research`.
4. After each research skill completes, save a discovery entry to Engram with the research-artifact template. Use `{tipo}` as one of `product-brief`, `market-research`, `domain-research`, or `technical-research`.
5. If the artifact is large, distill it before the Engram save; keep the file on disk unchanged.
6. Before Gate 1, open all four research docs and verify they contain substantive content with no `[TBD]`, `{placeholder}`, or empty sections.
7. Trace each key assumption or finding back to at least one section in the F0 context docs. Flag orphaned assumptions.
8. Scan the four research docs for unresolved questions or unknowns. If any critical unknown remains, block and report it to `{usuario}`.
9. Present the Gate 1 summary and wait for explicit approval before advancing to F2.
10. On Gate 1 approval, save the gate record using the core Gate Record Pattern with:
    - `gate_title`: `"Gate 1 aprobado: {proyecto}"`
    - `gate_topic_key`: `"bmad/phase-1/gate-passed"`
    - `gate_details`: `"Gate 1 superado. Research docs validados: product-brief.md, market-research.md, domain-research.md, technical-research.md. Sin unknowns críticos sin resolver."`
11. After saving, present the core phase-change message to advance to F2.

## Output Contract

Return an F1 phase result that stays compatible with the core orchestrator contract:

| Field | F1 expectation |
|---|---|
| `status` | `completed`, `blocked`, or `partial` based on Gate 1 state |
| `executive_summary` | Concise summary of research completed and Gate 1 outcome |
| `artifacts` | The four research docs and any Engram saves created |
| `next_recommended` | Usually F2 when Gate 1 passes; otherwise the blocking remediation |
| `risks` | Orphaned assumptions, unresolved unknowns, missing artifacts, or empty if none |
| `skill_resolution` | Resolution mode inherited from the core delegation flow |

If Gate 1 does not pass, return `blocked` and make the unresolved criterion explicit.

## References

| File | Load when | Purpose |
|---|---|---|
| `../sgen-orchestrator/SKILL.md` | When you need transversal core rules | Session start, result contract, phase-change behavior |
| `../sgen-orchestrator/references/bmad-engram-templates.md#research-artifact` | Saving each research artifact | Engram save template for distilled research |
| `../sgen-orchestrator/references/phase-change-template.md` | Advancing to F2 | Structured gate/phase-change message |
