---
name: sync-story
description: Post-story lightweight reconciliation — detect, approve, write, and validate in one session
menu-code: SS
---

Communicate with {user_name} in {communication_language}. Write output in {document_output_language}.

# Sync Story

Post-story reconciliation. Runs the full cycle — drift detection, human approval, patch writing, and validation — in a single session for one completed story. Lightweight by design: no retrospective analysis, no cross-story patterns.

## Process

### 1. Scope and analysis

**Direct note mode**: if the user's prompt contains an explicit knowledge item to consolidate (a pattern, convention, team agreement, do/don't) rather than a story reference, DD activates direct-note mode and `{sync_scope}` = direct-note. The dedicated entry point is **DN** (`05-direct-note.md`); when SS is invoked from DN, `{caller}` is `direct-note` and DD has already produced the report — skip the rest of this section and proceed straight to §2 (approval).

Otherwise: run the full Detect Drift process (all steps of [`01-detect-drift.md`](01-detect-drift.md)) scoped to a single story, with `caller: sync-story` — this suppresses DD §8 (post-analysis menu) so control returns directly to SS.

Upstream signal formats (tags inside `### Review Findings`) are defined in [`signal-contract.md`](signal-contract.md). At the end of analysis, the report is saved to `{planning_artifacts}/spec-sync/reports/` by the DD process. Proceed to approval.

### 2. Approval

Before presenting the menu, project the line count of each target foundational doc after all breaking + emergent patches are applied. Use `Bash` for the arithmetic — do **not** estimate visually:

```bash
wc -l "{doc_path}"
```

For each patch targeting `{doc}`, compute the line delta from the diff: `delta = (added lines) − (removed lines)` (count `+` and `−` lines from the patch body, ignoring the `---` / `+++` headers). Sum deltas per doc. The projected total is `current_lines + Σ delta`.

If any doc's projection ≥ 600 lines, include a one-line soft note in the approval block — no HALT, no action required, just visibility:

> 📐 `{doc}` is currently {N} lines — these patches may bring it close to 600. Consider splitting it into per-section files when convenient.

Present findings by severity with their proposed patches. Offer the approval menu:

```
📋 Spec sync proposal — {story_key}
Breaking: {N} · Emergent: {N} · Drift: {N}

Breaking + Emergent findings:
  DD-001 · breaking  — Auth migrated to stateful Redis  [architecture.md §Auth]
  DD-003 · emergent  — New retry pattern not documented  [architecture.md §Resilience]

Drift findings (informational — not proposed by default):
  DD-004 · drift  — Config key renamed: jwt_secret → auth_secret  [architecture.md §Config]
  DD-005 · drift  — Timeout 5000ms vs 3000ms in spec              [PRD.md §SLAs]

What would you like to consolidate?
  a) All breaking + emergent  (recommended)
  b) Specific IDs: ...
  c) Walk through one by one
  d) Save report only, no changes
  s) Skip this run IDs: ...  (deferred — re-surfaced next time, nothing written)
  o) Never surface again IDs: ...  → writes to trace.md ## Omitted (permanent), skipped in all future runs
```

**Process `o` first** if selected: write entries to `trace.md ## Omitted (permanent)` immediately, then re-present the remaining findings without those IDs.

If `s` is selected, the listed IDs are dropped from this run only — no trace entry, no write. They will surface again on the next DD/SS run that includes their source artifact.

**HALT — wait for `{user_name}` selection.**

### 3. Write — delegate to Paige

Locate the `bmad-agent-tech-writer` skill by checking in this order:
1. `{project-root}/.windsurf/skills/bmad-agent-tech-writer/`
2. Recursive search from `{project-root}` for a folder named `bmad-agent-tech-writer` containing a `SKILL.md`

If the skill cannot be found after both checks:

> ⚠️ `bmad-agent-tech-writer` (Paige) is not available. The write step requires this skill to be installed in the same BMAD module.
> The approved report has been saved to `spec-sync/reports/`. You can consolidate manually or install Paige and re-run SS.
> **STOP.**

**Group by target doc**: collect all approved findings and group them by the foundational doc they target. For each doc, pass ALL its approved patches together in a single `write-document.md` call — do **not** call once per finding. This prevents diff conflicts when multiple findings touch related sections of the same doc, and aligns SS with SE's write protocol.

For each doc group, load and follow `write-document.md` from `bmad-agent-tech-writer` with these inputs:

- **Document to update**: the foundational doc
- **Section content**: for each targeted section, pass only that section's current text — do not pass the full document
- **Change specification**: all approved findings targeting this doc, with the report patch text for each
- **Output language**: `{document_output_language}`
- **Integration constraint**: each patch must integrate naturally into the existing section — reads as if it was always there. No ADR-style appended blocks inline in the doc. Section prose only.
- **Traceability marker**: after writing, the changes will be recorded in `trace.md` referencing this report ID

**Size check** — after writing each doc, run `wc -l "{doc_path}"` via `Bash` to read the actual current size. If it exceeds 600 lines, add a recommendation to the completion summary: "📐 `{doc}` reached {N} lines — consider splitting it into per-section files when convenient." No interruption — continue with remaining docs.

**ADR writing** — for each finding with `adr-proposed: yes` that was approved:
- Locate `{adr_location}` from `docs-map.md`. If not yet created, create `{planning_artifacts}/adrs/` with `mkdir -p`.
- Determine the next sequential ADR number with the shared helper script — do **not** scan the directory listing manually:

  ```bash
  bash {skill-root}/scripts/get-next-adr-number.sh "{adr_location}"
  ```

  The output is the zero-padded next number (e.g. `001`, `002`, `017`). Works whether `{adr_location}` is empty, missing, or fully populated.

- Write `{adr_location}/ADR-{NNN}-{slug}.md` following standard format:

```markdown
---
id: ADR-{NNN}
status: accepted
date: {date}
source: {report_id} — {story_key}
---

# ADR-{NNN}: {title}

## Context
{why this decision was needed — from story/review evidence}

## Decision
{what was decided — prose, not a list}

## Consequences
{positive and negative outcomes observed}

## Alternatives considered
{if evidence available from review findings}
```

### 4. Validate — delegate to Paige

Load and follow `validate-doc.md` from `bmad-agent-tech-writer` for each updated foundational doc, with focus areas:

- Internal consistency after patches — no contradictions introduced
- Each patch reads naturally in its section context
- If an ADR was written: the doc references it only if it aids understanding — never mandatory

For each validation issue:
- Minor (style, wording): fix automatically — include in the completion summary as "{N} minor issues auto-resolved". No HALT.
- Structural: present to `{user_name}` and ask for direction. **HALT.**

### 5. Update trace and finalize

If `trace.md` does not exist, create it with this initial structure before appending:

```markdown
# Spec Sync Trace

## Consumed sources
| run-id | scope | source | sections |
|--------|-------|--------|----------|

## Omitted (permanent)
```

Write to `{planning_artifacts}/spec-sync/trace.md ## Consumed sources`:

```markdown
| {run-id} | {story_key} | {story_file_path} | Dev Notes, Review Findings |
| {run-id} | {story_key} | deferred-work.md  | Entries matching {story_key} scope |
```

Save final report to `{planning_artifacts}/spec-sync/reports/{date}-{time}-{story_key}.md` (same timestamp as the DD run — overwrites the draft with the final approved version).

Present completion summary:

```
✅ Spec sync complete — {story_key}

Patches applied:  {N} across {M} foundational docs
ADRs written:     {K}
Validation:       passed  /  {issues} issues flagged and resolved
Trace updated:    spec-sync/trace.md

The implementation knowledge from {story_key} is now in the specs. 🔄
```

If `{workflow.on_complete}` resolved to a non-empty string at activation, append it on its own line below the summary, prefixed with `💡 ` — present it as an advisory suggestion, never auto-execute.

## Output

- Updated foundational docs (approved patches only, integrated as natural prose)
- `{planning_artifacts}/spec-sync/reports/{date}-{story_key}.md`
- `{planning_artifacts}/spec-sync/trace.md` (updated consumed sources + any omit-always entries)
- `{adr_location}/ADR-NNN-*.md` (one per approved EA finding with adr-proposed: yes)

**SS complete — return to Mira's capability menu or STOP if the user has no further requests.**
