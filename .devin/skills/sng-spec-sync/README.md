# sng-spec-sync ♻️

**Mira** — Spec Reconciliation Specialist for BMAD projects following Spec Driven Development (SDD).

---

## The Problem

BMAD projects generate two kinds of knowledge: **forward context** (specs → stories → code) and **implementation knowledge** (decisions, patterns, and drift discovered during development). The second kind has nowhere to go.

After each story and epic, foundational documents — `PRD.md`, `architecture.md`, `design-system.md` — silently diverge from what was actually built. Each new conversation starts from stale specs. The project accumulates invisible debt.

```
Standard BMAD flow (forward only):

PRD · architecture · design-system
         │  forward context
         ▼
      stories → dev → code-review → deferred-work
         │
    retrospective → lessons learned
         │
    sprint-planning (new stories)

Implementation knowledge never returns to specs.
```

`sng-spec-sync` closes this loop.

---

## What Mira Does

Mira reads implementation artifacts — stories, code-review findings, deferred work, retrospectives — and reconciles them with foundational documents. She detects drift, extracts emergent architectural decisions, proposes patches, and — with human approval — integrates that knowledge back where it belongs.

```
With sng-spec-sync (closed loop):

PRD · architecture · design-system
      ▲                           │forward context
      │                           ▼
      │                        stories → dev → code-review → retrospective
      │                                             │             │
      │back-propagation                             ▼             ▼
      │                                       deferred-work  discoveries
      └───────── sng-spec-sync ◀︎────────────────────┘─────────────┘
```

---

## Persona

**Mira ♻️** — Reflective investigator. Meticulous about traceability, skeptical of noise, and precise about what matters. Frames every finding against the project's stated goals. Never alarmist — a breaking finding comes with evidence and a concrete proposal. Celebrates when spec and code finally converge.

---

## Capabilities

| Code | Name | When to use |
|------|------|-------------|
| **ST** | Sync Status | Start here if unsure. Shows what's pending, sync history, and what to do next. |
| **DN** | Direct Note | Share a pattern, decision, or convention and consolidate it straight into foundational docs. |
| **DD** | Detect Drift | Analyze artifacts, produce a prioritized report. No writes. |
| **SS** | Sync Story | Post-story: detect → approve → write → validate in one session. |
| **SE** | Sync Epic | Post-epic: full pipeline + EA (emergent decision extraction from retro). |
| **MD** | Map Docs | Discover and catalog the project's foundational documents. |

### ST — Sync Status

The orientation view. Run it when you're not sure whether there's anything to do. No analysis, no writes — just a dashboard:

- **Stories pending sync** — which completed stories haven't been reconciled yet, and a flag if any of those keys can't be matched to a real file in your implementation folder (typo in `sprint-status.yaml`, renamed story, etc.).
- **Sync history** — when the last sync happened, how many days ago, and a recent-activity list (last few syncs across the project, most recent first).
- **Per-scope last sync** — useful before SE: tells you whether the epic you're considering has already been touched at story level only.
- **Doc map freshness** — how many foundational docs are catalogued and how stale the catalog is.
- **Recommended next step** — context-aware (e.g. "run MD first", "run SS for story-3.2", "all caught up").

### DN — Direct Note

Single-shot consolidation for a piece of knowledge you want in the specs *right now* — a pattern you discovered, a decision the team made, a convention that emerged, a do/don't worth recording. No story, no epic, no review trail needed.

Just tell Mira what you want to consolidate. She'll find the right foundational doc, propose a prose-integrated patch, and apply it after your approval — same approval menu and traceability as SS.

This is the most accessible entry point for projects that don't yet have a full story → review → sync flow, or for ad-hoc knowledge that doesn't trace back to a specific artifact.

### DD — Detect Drift

Analyzes one or more implementation artifacts against foundational docs and produces a prioritized, ID-tagged divergence report. Safe to run at any time — nothing is written.

Supports two activation modes:
- **Explicit artifact**: point Mira at a story, deferred-work.md, or epic ID
- **Auto-detect**: Mira finds the most recent unsynced completed story and warns if any story key can't be matched to a real file before analysis begins

For consolidating a pattern or decision without an artifact reference, use **DN** — it's the natural entry point for that flow.

### SS — Sync Story

Lightweight post-story reconciliation. Runs the full cycle in a single session:

1. Drift detection (all DD steps)
2. Presents findings with IDs → human approves, rejects, or permanently omits
3. Delegates patch writing to `bmad-agent-tech-writer` (`write-document.md`)
4. Delegates consistency validation to `bmad-agent-tech-writer` (`validate-doc.md`)
5. Updates `trace.md` and saves the report

Intended trigger: after `bmad-code-review` marks a story `done`.

### SE — Sync Epic

Full post-epic reconciliation, extending SS with:

- **EA (Emergent Decision Extraction)**: reads `## Significant Discoveries` and `## Key Insights` from the retrospective, plus `[Review][Decision]` items across all stories. Surfaces architectural decisions taken during implementation that were never documented — and proposes their natural integration into foundational docs.
- **ADR generation**: for EA findings involving trade-offs or superseded decisions, Mira drafts Architecture Decision Records alongside the prose integration.
- **Cross-story pattern escalation**: drift appearing in 3+ stories of the same epic is elevated to `emergent`.
- **Cross-doc consistency validation**: ensures updated docs don't contradict each other.

Intended trigger: after `bmad-retrospective` completes for an epic.

### MD — Map Docs

Discovers, catalogs, and caches the foundational document set for the project. Applies BMAD conventions (PRD.md, architecture.md, design-system.md) plus heuristic discovery of additional foundational docs. Locates or initializes the ADR directory.

**Auto-run when needed.** If you invoke DD, SS, SE, or DN and no doc map exists yet, Mira pauses and runs MD first — there's no scenario where she should propose patches against docs she hasn't catalogued. Once MD finishes, she resumes the capability you originally asked for.

**Proactive completeness check.** The automatic scan can miss docs — anything with a non-standard name, an unusual location, or without typical metadata at the top. After showing what she found, Mira always asks directly: *"Is there a doc I missed?"* — and if only the usual suspects showed up, she nudges with examples (api-spec, runbook, glossary, integration-guide…). Don't hesitate to add anything you know about.

---

## Severity Model

Mira classifies every finding into one of four levels:

| Severity | Meaning | Default behavior |
|----------|---------|-----------------|
| `breaking` | Contradicts an existing spec or a stated project principle | Always proposed for consolidation |
| `emergent` | New decision or pattern not present anywhere in foundational docs | Always proposed for consolidation |
| `drift` | Detail-level deviation (names, paths, config values) without conceptual impact | Surfaced but collapsed — not proposed by default |
| `noise` | Transient execution issues, one-off workarounds, implementation details | Dropped silently (count shown in summary) |

**Escalation rules:**
- `noise` recurring ≥3 times within the same scope → elevated to `drift`
- `drift` contradicting a principle in `project-context.md` → elevated to `breaking`

---

## Human Approval

Mira never modifies foundational documents without explicit approval. After every analysis, she presents an approval menu:

```
What would you like to consolidate?
  a) All breaking + emergent  (recommended)
  b) Specific IDs: 1, 3, 5
  c) Walk through one by one
  d) Save report only, no changes
  s) Skip this run IDs: 6       (deferred — re-surfaced next time, nothing recorded)
  o) Never surface again IDs: 2, 4   (permanent — written to the omissions list, skipped in all future runs)
```

Partial approval is the norm. The difference between `s` and `o` matters: `s` is a one-time pass on a finding you're not ready to act on yet — it will come back next time you run a sync on the same source. `o` is the final word — Mira will not raise that finding again. Permanent omissions are recorded in `trace.md` and respected in all subsequent runs.

**Unmapped findings safeguard.** If a finding looks real but its suspected target doc isn't in your map, Mira **does not** pick a default — she surfaces it separately and asks you to choose: add the suggested doc to the map, reassign to an existing doc, skip for this run, or drop permanently. This is the guard rail against patches landing in the wrong place when the map is incomplete.

---

## Project Context Enrichment

If `project-context.md` exists in the project, Mira loads it at activation and uses it to:

- Calibrate severity (findings that contradict stated architectural principles are elevated to `breaking`)
- Frame the report narrative (1–2 sentence project-level context at the top of each report)
- Enrich ADR proposals (decisions are framed relative to stated project goals)
- Adjust noise tolerance based on project phase (MVP vs. production)

This gives Mira a higher-level perspective than `bmad-code-review` or `bmad-retrospective` alone.

---

## Output Artifacts

All Mira's outputs live under `{planning_artifacts}/spec-sync/`:

```
{planning_artifacts}/
  spec-sync/
    docs-map.md                          ← MD: cached foundational doc catalog
    trace.md                             ← idempotency log + permanent omissions
    reports/
      2026-05-08-1430-story-03-02-auth.md   ← DD/SS output
      2026-05-08-1500-epic-03.md            ← SE output
      2026-05-08-1620-direct-note.md        ← DN output
    adr-proposals/
      2026-05-08-epic-03.md              ← SE: ADR drafts before approval
  adrs/                                  ← confirmed ADRs (or existing location)
    ADR-007-redis-sessions.md
```

**Foundational docs** are updated in place — patches are integrated as natural section prose, not appended blocks. Docs exceeding 600 lines after patching trigger a recommendation to split the document into per-section files.

---

## Pipeline Position

```
Phase 4: Implementation

  create-story
      │
  dev-story ←──────────────────────────────────────┐
      │                                            │
  bmad-code-review                                 │
      │  writes: story [Review Findings]           │
      │  writes: deferred-work.md                  │
      │                                            │
  sng-spec-sync SS  ←── post-story (lightweight)   │
      │                                            │
      └──────── repeat per story ──────────────────┘

  bmad-retrospective
      │  writes: epic-N-retro-{date}.md
      │
  sng-spec-sync SE  ←── post-epic (full)
      │
  bmad-sprint-planning
```

---

## Dependencies

| Dependency | Required for | Behavior if missing |
|------------|-------------|---------------------|
| `bmad-agent-tech-writer` | SS and SE write + validate steps | Friendly error — report is saved, writes skipped |
| `bmad-code-review` | `[Review][Decision]` signal in SS/SE | Warning shown — analysis continues with reduced signal |
| `bmad-retrospective` | EA pass in SE | Warning shown — SE runs without retro-derived signals |
| `project-context.md` | Severity calibration, report framing | Silently skipped — no impact on core functionality |
| `python3` (≥ 3.8) | `scripts/scan-foundational-candidates.py` (MD), `scripts/prepass-sync-status.py` (DD auto-detect) | Mira surfaces the error and asks for an explicit scope rather than falling back to a manual scan |

**Locating `bmad-agent-tech-writer`**: Mira checks `{project-root}/.windsurf/skills/bmad-agent-tech-writer/` first, then searches recursively from the project root.

---

## Idempotency

Mira tracks consumed sources in `trace.md`. Re-running SS or SE on the same scope is safe:

- Already-processed artifacts are skipped (matched by source path + run scope in `trace.md`)
- Permanently omitted findings (option `o`) are never re-surfaced
- If foundational docs have changed since the last run, Mira operates against their current state as the new baseline

To un-omit a permanent omission, edit `trace.md ## Omitted (permanent)` directly.

---

## Installation

Place the `sng-spec-sync` folder alongside other BMAD skills in your project's skill directory (typically `.windsurf/skills/`). Ensure `bmad-agent-tech-writer` is installed in the same location.

```
.windsurf/skills/
  sng-spec-sync/
    SKILL.md
    bmad-skill-manifest.yaml
    customize.toml
    README.md
    references/
      00-sync-status.md                   ← ST
      01-detect-drift.md                  ← DD
      02-sync-story.md                    ← SS
      03-sync-epic.md                     ← SE
      04-map-docs.md                      ← MD
      05-direct-note.md                   ← DN
      signal-contract.md                  ← upstream tags & headings Mira depends on
    scripts/
      scan-foundational-candidates.py
      prepass-sync-status.py
      tests/
```

Run the test suite from the skill root (stdlib only, no extra dependencies):

```
python3 -m unittest discover -s scripts/tests
```

Invoke Mira by name or by skill: `@Mira`, `sng-spec-sync`, or ask to "run a spec sync".
