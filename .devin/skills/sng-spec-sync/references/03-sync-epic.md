---
name: sync-epic
description: Full post-epic reconciliation including EA (emergent decision extraction from retro and review findings), cross-story pattern detection, approval, write, and validate in one session
menu-code: SE
---

Communicate with {user_name} in {communication_language}. Write output in {document_output_language}.

# Sync Epic

Full post-epic reconciliation. Extends SS with retrospective-driven emergent decision extraction (EA), cross-story pattern detection, and ADR propagation. Closes the SDD feedback loop at epic granularity in one session.

## Process

### 1. Epic scope determination

**Direct note mode**: if the user's prompt contains an explicit knowledge item to consolidate rather than an epic reference, the DD process will activate direct note mode automatically — `{sync_scope}` = direct-note. Skip scope determination; proceed directly to the approval step with the generated report.

**If the user provided an epic number or identifier**: use it directly. Set `{epic_num}`.

**If no input provided**, auto-detect:
1. Load `{implementation_artifacts}/sprint-status.yaml`
2. Load `{planning_artifacts}/spec-sync/trace.md` — read `## Consumed sources`
3. Find the highest epic where all stories have `status: done` and no trace entry exists for this epic scope.
4. Present a single confirmation — content depends on retrospective status:

   **Retrospective done:**
   > "I found Epic {N} — all {M} stories complete, retrospective done, not yet synced. Proceed?"

   **Retrospective not done:**
   > "I found Epic {N} — {M} stories complete, retrospective not yet done.
   > ⚠️ Running without the retrospective reduces emergent decision coverage significantly. Recommend running the retrospective first.
   > Proceed with partial coverage, or wait? [proceed / wait]"

**HALT — wait for confirmation.**

If `trace.md` contains story-level entries for stories belonging to this epic, show:
> "Some stories in this epic were already synced individually — their findings are already in the docs and won't be re-surfaced. SE's value here is emergent decision extraction from the retrospective and cross-story pattern detection."
Otherwise show nothing.

### 2. Load all source artifacts

Upstream signals (`[Review][*]` tags, retro section headings) are formalized in [`signal-contract.md`](signal-contract.md). Refer to it for the exact strings; do not duplicate the contract inline.

**Per story** (scan `{implementation_artifacts}/{epic_num}-*-*.md`):
Process stories **sequentially** — extract signals from one story before loading the next. Keep only extracted summaries in context; release full story text after extraction.
- **Read `### Review Findings` only** (not the full story). Flag missing ones:
  > ⚠️ Story {key} has no `### Review Findings` section. `bmad-code-review` may not have been run.
  If `### Review Findings` is absent or thin (<2 tags per signal-contract), also load that story's `## Tasks` / dev notes section.
- Note frontmatter `context:` references for on-demand loading — do not load them now.

**Shared epic artifacts:**
- `{implementation_artifacts}/deferred-work.md` — read only heading block(s) matching this epic's story keys or date range, not the full file.
- `{implementation_artifacts}/epic-{epic_num}-retro-*.md` — extract sections in the priority order from signal-contract (`## Significant Discoveries` → `## Key Insights and Learnings` → `## Technical Debt` → categorized action items), **stopping early** when signal is sufficient (≥3 EA candidates).

If retro file not found:
> ⚠️ No retrospective found for Epic {epic_num}. EA will rely on story review findings only.

**Foundational docs**: load `docs-map.md` — if missing, inform `{user_name}`:
  > "No doc map found for this project. I'll discover your foundational docs before continuing — this only needs to happen once."
  Then run Map Docs (MD) interactively. **SE will resume from this point once MD completes.** Load individual doc sections on demand during analysis — do not load full docs upfront.

### 3. EA — Emergent Decision Extraction

Before running general drift analysis, execute an EA pass across all source artifacts. This surfaces architectural decisions taken during implementation that are absent from foundational docs — the knowledge that would otherwise stay buried.

**Signal sources in priority order** (tag/heading strings per [`signal-contract.md`](signal-contract.md)):

| Signal | Source | EA classification |
|--------|--------|-------------------|
| `## Significant Discoveries` in retro | architectural assumptions proven wrong | `breaking` or `emergent` |
| `[Review][Decision]` items in stories | explicit decisions taken during review | `emergent` |
| Same `[Review][Patch]` issue in 3+ stories | cross-story recurring pattern | `emergent` (escalated) |
| `## Technical Debt` entries with architectural scope | retro | `emergent` minimum |
| `## Key Insights` describing new patterns adopted | retro | `emergent` |

**For each EA candidate, determine:**
1. Is this decision already documented anywhere in foundational docs?
   - **If yes — verify**: does the existing section describe the decision *as actually implemented*, or does it describe a different approach that has since been superseded?
     - Existing doc matches implementation → DD drift finding (detail-level correction), not EA.
     - Existing doc describes a *different* approach (section exists but is contradicted by implementation) → **still an EA finding**, classified `breaking`. The topic is present but the documented reality diverged from what was built.
   - **If no** → EA finding.
2. Is it a new decision with lasting architectural impact? → EA finding.
3. Target: which doc and section should absorb this knowledge as natural prose?
4. ADR warranted? → Yes if it supersedes a prior documented decision, or if it involves a significant trade-off with lasting architectural impact. A preference choice or an implementation detail that happened to work out does not warrant an ADR.

Assign IDs: `EA-001`, `EA-002`, …

For each EA finding, prepare:
- Target doc + section for prose integration
- Proposed prose addition (reads as natural section update — never appended as a block)
- ADR draft if warranted (Context / Decision / Consequences / Alternatives considered)

### 4. Cross-story drift analysis

Run the full Detect Drift process (all steps from `01-detect-drift.md`) across all epic stories, with `caller: sync-epic` — this suppresses DD §8 (post-analysis menu) so control returns directly to SE. Additional rules for epic scope:

- **EA dedup**: if a DD finding and an EA finding target the same doc section, merge them: use the EA finding's proposed patch and ADR draft; combine both source references under `source:`; label as `EA-NNN (evidence also from DD-NNN)`. Drop the standalone DD entry — only the merged EA finding appears in the report.
- **Cross-story escalation**: `drift` findings appearing in 3+ stories of the same epic → escalate to `emergent`.
- **Omit-always filter**: applies as in DD.

### 5. Build unified report

Save to `{planning_artifacts}/spec-sync/reports/{date}-{time}-epic-{epic_num}.md` (where `{time}` = `HHmm`):

```markdown
---
run-id: {date}T{time}Z
scope: epic-{epic_num}
stories: [{list of story keys}]
generated-by: Mira (sng-spec-sync)
foundational-docs: [{list of F-IDs analyzed}]
---

# Spec Sync Report — Epic {epic_num}

> {1-2 sentence framing from project-context connecting the epic's findings to project goals.
>  Omit entirely if project-context.md was not found.}

## Summary
Breaking: {N} · Emergent: {N} (incl. {K} from EA) · Drift: {N} · ADRs proposed: {M} · Noise: {R} dropped

---

## In-scope divergences

### EA-001 · emergent
**Source:** `epic-{N}-retro.md` → Significant Discoveries + `story-03-02-auth.md` → `[Review][Decision]`
**Affects:** `architecture.md` §Auth Strategy
**Summary:** Redis-backed sessions adopted as auth persistence — stateful pattern, undocumented.
**Proposed integration:** [prose patch for target section]
**ADR proposed:** Yes — ADR-007-redis-sessions.md

### DD-002 · breaking
**Source:** `story-03-04-api.md` → `[Review][Decision]`
**Affects:** `PRD.md` §API Contracts
**Project-context conflict:** "versioned public API" principle
**Summary:** Breaking change introduced without version bump.
**Proposed patch:**
\`\`\`diff
...
\`\`\`
**ADR proposed:** No

---

## Drift findings (collapsed)

<details>
<summary>Show {N} drift findings</summary>
...
</details>

---

## Legacy drift (informational — out of current scope)

<details>
<summary>Show {N} legacy findings</summary>
...
</details>

---

## EA — ADR Proposals

### Proposed: ADR-007 — Redis-backed session persistence
**Status:** proposed
**Context:** {from retro Significant Discoveries + story review evidence}
**Decision:** {what was decided}
**Consequences:** {positive and negative as observed}
**Alternatives considered:** {if evidence available}
```

Also save ADR proposals separately to `{planning_artifacts}/spec-sync/adr-proposals/{date}-{time}-epic-{epic_num}.md` (same ADR drafts, standalone file for reference).

### 6. Present report and approval

Before presenting the menu, project the line count of each target foundational doc after all approved patches are applied. Use `Bash` for the arithmetic — do **not** estimate visually:

```bash
wc -l "{doc_path}"
```

For each patch targeting `{doc}`, compute `delta = (added lines) − (removed lines)` from the diff body (count `+` and `−` lines, ignore `---` / `+++` headers). Sum deltas per doc. The projected total is `current_lines + Σ delta`.

If any doc's projection ≥ 600 lines, include a one-line soft note in the approval block — no HALT, no action required, just visibility:

> 📐 `{doc}` is currently {N} lines — these patches may bring it close to 600. Consider splitting it into per-section files when convenient.

```
📊 Epic {epic_num} spec sync — analysis complete
Breaking: {N} · Emergent: {N} ({K} from EA) · Drift: {N} · ADRs proposed: {M}

EA + Breaking + Emergent findings:
  EA-001 · emergent  — Redis-backed sessions adopted as auth persistence  [architecture.md §Auth]
  DD-002 · breaking  — Breaking API change without version bump            [PRD.md §API Contracts]

Drift findings (informational — not proposed by default):
  DD-010 · drift  — Config key renamed: jwt_secret → auth_secret  [architecture.md §Config]
  DD-011 · drift  — Timeout 5000ms vs 3000ms in spec              [PRD.md §SLAs]

What would you like to consolidate?
  a) All breaking + emergent  (recommended)
  b) Specific IDs: ...
  c) Walk through one by one
  d) Save report only, no changes
  s) Skip this run IDs: ...  (deferred — re-surfaced next time, nothing written)
  o) Never surface again IDs: ...  → writes to trace.md ## Omitted (permanent), skipped in all future runs
```

Process `o` first if selected: write entries to `trace.md ## Omitted (permanent)` immediately, then re-present the remaining findings without those IDs.

If `s` is selected, the listed IDs are dropped from this run only — no trace entry, no write. They will surface again on the next DD/SE run that includes their source artifact.

**HALT — wait for `{user_name}`.**

### 7. Write — delegate to Paige

Locate the `bmad-agent-tech-writer` skill by checking in this order:
1. `{project-root}/.windsurf/skills/bmad-agent-tech-writer/`
2. Recursive search from `{project-root}` for a folder named `bmad-agent-tech-writer` containing a `SKILL.md`

If not found after both checks: friendly failure (same as SS §3), save report, STOP.

**Write order**: EA integrations first (foundational decisions), then DD patches (detail corrections). This order matters — a DD patch may reference context that EA just established.

**Group by target doc**: for each target foundational doc, collect ALL approved changes — EA integrations AND DD patches targeting that doc — and pass them together in a single `write-document.md` call. Do not make separate passes for EA and DD on the same doc; this prevents diff conflicts when multiple changes affect related sections of the same document.

For each write pass, follow `write-document.md` with inputs:
- **Document to update**: the foundational doc
- **Section content**: for each targeted section, pass only that section's current text — do not pass the full document
- **Change specification**: all approved findings targeting this doc, in order (EA first, then DD)
- **Output language**: `{document_output_language}`
- **Integration constraint**: each change reads as natural section prose — no appended blocks, no inline ADR citations unless they genuinely aid a reader's understanding

**Size check** — after writing each doc, run `wc -l "{doc_path}"` via `Bash`. If the result exceeds 600 lines, add a recommendation to the completion summary: "📐 `{doc}` reached {N} lines — consider splitting it into per-section files when convenient." No interruption — continue with remaining docs.

**ADR writing**: for each approved finding with `adr-proposed: yes`:
- Locate `{adr_location}` from `docs-map.md`. If not yet created, run `mkdir -p "{planning_artifacts}/adrs"`.
- Determine the next sequential ADR number with the shared helper script — do **not** scan the directory listing manually:

  ```bash
  bash {skill-root}/scripts/get-next-adr-number.sh "{adr_location}"
  ```

  When writing multiple ADRs in a single epic run, increment locally between writes (the script reads disk state, not in-flight numbers).

- Write `{adr_location}/ADR-{NNN}-{slug}.md` (same format as SS §3)

### 8. Validate — delegate to Paige

Load and follow `validate-doc.md` from `bmad-agent-tech-writer` for each updated foundational doc.

At epic scale, also check **cross-doc consistency**:
- `architecture.md` and `design-system.md` not contradicting each other post-patches
- `PRD.md` requirements still coherent with updated architecture decisions
- No orphan references to superseded decisions in any doc

Present issues to `{user_name}`. Handle minor issues automatically; structural issues require direction.

### 9. Update trace and finalize

If `trace.md` does not exist, create it with this initial structure before appending:

```markdown
# Spec Sync Trace

## Consumed sources
| run-id | scope | source | sections |
|--------|-------|--------|----------|

## Omitted (permanent)
```

Write to `{planning_artifacts}/spec-sync/trace.md ## Consumed sources` — one entry per source artifact:

```markdown
| {run-id} | epic-{N} | {story_file} | Dev Notes, Review Findings |  (one row per story)
| {run-id} | epic-{N} | deferred-work.md | Epic {N} scope |
| {run-id} | epic-{N} | epic-{N}-retro-{date}.md | Significant Discoveries, Key Insights, Technical Debt |
```

Write `o` selections to `## Omitted (permanent)`.

Present completion summary:

```
✅ Epic {epic_num} spec sync complete

Patches applied:      {N} across {M} foundational docs
EA integrations:      {K} emergent decisions consolidated
ADRs written:         {J} to {adr_location}
Validation:           passed  /  {issues} issues flagged and resolved
Trace updated:        spec-sync/trace.md

The SDD feedback loop for Epic {epic_num} is closed.
Implementation knowledge has returned to its origin. 🔄
```

If `{workflow.on_complete}` resolved to a non-empty string at activation, append it on its own line below the summary, prefixed with `💡 ` — present it as an advisory suggestion, never auto-execute.

## Output

- Updated foundational docs (approved patches + EA integrations as natural prose)
- `{planning_artifacts}/spec-sync/reports/{date}-epic-{epic_num}.md`
- `{planning_artifacts}/spec-sync/adr-proposals/{date}-epic-{epic_num}.md`
- `{adr_location}/ADR-NNN-*.md` (one per approved EA finding with adr-proposed: yes)
- `{planning_artifacts}/spec-sync/trace.md` (updated consumed sources + omit-always entries)

**SE complete — return to Mira's capability menu or STOP if the user has no further requests.**
