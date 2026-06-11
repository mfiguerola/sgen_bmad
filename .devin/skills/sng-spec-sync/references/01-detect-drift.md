---
name: detect-drift
description: Analyze implementation artifacts against foundational docs and produce a prioritized divergence report
menu-code: DD
---

Communicate with {user_name} in {communication_language}. Write output in {document_output_language}.

# Detect Drift

Analyze implementation artifacts against foundational docs. Produce a prioritized, ID-tagged divergence report. No writes to foundational docs in this capability — use SS or SE to consolidate.

## Process

### 1. Determine scope

**Direct note mode** — if the user's prompt contains an explicit piece of knowledge to consolidate (a pattern, a do/don't, an architectural note, a convention, a team agreement) rather than a reference to an artifact:
- Set `{sync_scope}` = `direct-note`
- Set `{direct_note}` = the explicit knowledge extracted from the prompt
- Skip §2 (artifact loading) entirely
- Proceed to §3 (load foundational docs) and §4 (project context) as normal
- In §5, the sole analysis source is `{direct_note}` — no story scanning, no code-review findings, no retro
- Finding source field: `direct note from {user_name} ({date})`

**If the user provided an explicit artifact reference** (story path, deferred-work.md, epic ID, or lessons-learned reference): use it directly. Set `{sync_scope}` accordingly.

**If no input provided**, auto-detect by running the deterministic prepass script — do **not** load `sprint-status.yaml` or `trace.md` into context manually:

```bash
python3 {skill-root}/scripts/prepass-sync-status.py \
  --sprint-status "{implementation_artifacts}/sprint-status.yaml" \
  --implementation-artifacts "{implementation_artifacts}" \
  --trace "{planning_artifacts}/spec-sync/trace.md"
```

(Omit `--trace` if the file does not exist.) The script returns JSON with `unsynced`, `unsynced_resolved` (each `{key, path}`), `unsynced_unresolved`, and `unsynced_ambiguous`. Full schema in [`00-sync-status.md`](00-sync-status.md) §1.

Act on the result:
1. **`unsynced_unresolved` non-empty**: warn `{user_name}` — *"Story key(s) {keys} appear in `sprint-status.yaml` but no matching file was found under `{implementation_artifacts}`. Naming mismatch? Skipping these from auto-detect."* — then proceed with the resolved subset only.
2. **`unsynced_ambiguous` non-empty**: warn — *"Story key(s) {keys} match multiple files; using the most specific match. Confirm before write if this matters."* — continue with the chosen path.
3. **Exactly one resolved candidate**: inform and proceed — "Analyzing story {key} — most recent unsynced story." No HALT.
4. **Multiple resolved candidates**: present the list as a numbered menu, wait for selection. **HALT.**
5. **Empty list (resolved and unresolved both empty)**: ask `{user_name}` to provide a story key, epic number, or file path. **HALT.**

If the script fails (sprint-status missing, non-zero exit), surface the error to `{user_name}` and ask for an explicit scope rather than falling back to a manual scan.

Set `{sync_scope}` once resolved. If a path was resolved by the script, carry it forward as `{story_file_path}` so §2 doesn't re-glob.

### 2. Load source artifacts

Upstream signals (`[Review][*]` tags, retro section headings) are formalized in [`signal-contract.md`](signal-contract.md). Read it once if you're unsure about the exact strings to look for — do not duplicate the contract inline.

**Story scope** (`{sync_scope}` = single story key):
- Load story file: use `{story_file_path}` if §1 already resolved it; otherwise glob `{implementation_artifacts}/{story_key}*.md`. **Read `### Review Findings` only** (not the full story). Flag if missing:
    > ⚠️ No `### Review Findings` section in this story. `bmad-code-review` may not have been run. Analysis will be based on story content only and may be incomplete.
  If `### Review Findings` is absent or contains fewer than 2 signals (per signal-contract tag formats), also load the `## Tasks` / dev notes section.
  - Extract frontmatter `context:` field — note referenced docs for on-demand loading in §5; do not load them now.
- Load `{implementation_artifacts}/deferred-work.md` — read only the heading block(s) matching this story key or date range, not the full file.

**Epic scope** (`{sync_scope}` = epic-N):
- Process stories **sequentially**: apply story-scope guidance above to each story one at a time. Keep only extracted signal summaries in context — release full story text after extraction.
- Load `{implementation_artifacts}/epic-{N}-retro-*.md` — extract sections per the priority order documented in [`signal-contract.md`](signal-contract.md) (Significant Discoveries → Key Insights and Learnings → Technical Debt → action items with architectural/design/API/data-model categories), **stopping early** when signal is sufficient (≥3 EA candidates).
- If retro not found:
  > ⚠️ No retrospective found for Epic {N}. Emergent decision extraction will rely on story review findings only. Consider running `bmad-retrospective` first for full coverage.

### 3. Load foundational docs

- Load `{planning_artifacts}/spec-sync/docs-map.md` — if missing, inform `{user_name}`:
  > "No doc map found for this project. I'll discover your foundational docs before continuing — this only needs to happen once."
  Then run Map Docs (MD) interactively. Once MD completes, resume this operation from this step.
- **Do not load foundational docs yet.** The map provides the available catalog; load individual doc sections on demand during §5 analysis.
- Load `{planning_artifacts}/spec-sync/trace.md` — read `## Omitted (permanent)` section

### 4. Load and apply project context

If `**/project-context.md` was not loaded at activation, attempt to load it now. If multiple files match, **halt and ask `{user_name}` which one to use** — record the chosen path for the rest of this session.

If found, extract:
- Stated architectural principles
- Tech stack and constraints
- Project phase (MVP, production, etc.)
- Business domain context

These inform severity calibration throughout the analysis:
- Finding contradicts a stated architectural principle → elevate to `breaking`
- Project phase = MVP/prototype → treat `drift` findings more permissively
- Domain context → informs whether a pattern deviation is cosmetic or meaningful

### 5. Analyze divergences

**Two-pass approach — minimizes doc reads:**
- **Pass 1 — Signal extraction**: scan source artifacts and identify all divergence candidates from signals ([Review][Decision] tags, Significant Discoveries, etc.). For each candidate record: source location, suspected target doc (F-ID from the map), suspected section. Do not read foundational docs yet.
- **Pass 2 — Targeted verification**: for each candidate, load only the specific section of the target doc. For docs >100 lines, read section headings first to locate the section, then fetch that section only. Batch candidates targeting the same doc — one read, multiple verifications. Release section content from context after classification.

Work through source artifacts systematically. For each finding, identify the divergence, its source, and which foundational doc section it affects.

**Signal sources, by priority** (tag/heading strings are defined in [`signal-contract.md`](signal-contract.md) — do not invent variants):

| Signal | Source | Default severity |
|--------|--------|-----------------|
| `[Review][Decision]` in story Review Findings | code-review explicit decisions | `emergent` |
| `## Significant Discoveries` in retro | architectural assumptions proven wrong | `breaking` or `emergent` |
| Implementation patterns absent from architecture.md | story dev notes, review feedback patterns | `emergent` |
| Spec assumptions contradicted by implementation | cross-analysis story vs. foundational doc | `breaking` |
| Same review feedback in 3+ stories | cross-story pattern scan | `emergent` (escalated from drift) |
| Detail-level deviations (names, paths, values, config) | story vs. spec comparison | `drift` |
| Transient failures, one-off workarounds, lite-model execution errors | deferred-work noise entries | `noise` |

**Escalation rules:**
- `noise` appearing ≥3 times within the same scope → escalate to `drift`
- `drift` contradicting a principle from project-context → escalate to `breaking`

**Legacy drift**: divergences identified during analysis that are traceable to pre-existing inconsistencies — present in foundational docs before the current artifact was created, not introduced by it. Record these separately under `## Legacy drift` in the report as informational only. They are not counted in summary totals and not proposed for consolidation in this run.

**Omit-always filter:**
Before assigning an ID, check `trace.md ## Omitted (permanent)`. If the finding matches an omitted entry (same source artifact + same affected doc section), skip it silently.

### 6. Classify findings and assign IDs

Assign sequential IDs: `DD-001`, `DD-002`, …

For each finding record:

```
id:            DD-NNN
severity:      breaking | emergent | drift | noise
source:        artifact path + section (e.g., story-03-02-auth.md → [Review][Decision])
affects:       foundational doc + section (e.g., architecture.md §Auth Strategy)
target_status: mapped | unmapped     ← see gate below
summary:       one-line description
detail:        full explanation with evidence
patch:         diff — choose the appropriate form:
               • Line-level diff if changes affect <5 lines in the target section
               • Full section replacement if ≥5 lines change in the same section
               • `new-section` if the target section does not yet exist — specify the insertion anchor (after which existing section to insert) and the full new section content
adr-proposed:  yes | no  (yes only for emergent with lasting architectural impact and trade-offs)
pc-conflict:   project-context principle violated, if applicable
```

**Target-mapping gate.** Before finalizing a finding, verify the proposed `affects:` doc is in `docs-map.md`:

- If the doc path matches an F-ID in the map → `target_status: mapped`. Proceed.
- If it does not match → `target_status: unmapped`. **Do not invent a target doc.** The finding is real and the divergence is documented, but where to consolidate is not Mira's call to make alone — the user knows which doc should own this knowledge. Keep the finding with its proposed `affects:` as a *suggestion* the user can confirm, override, or skip.

Unmapped findings are not dropped. They are surfaced in their own block (see §7) and triaged in §8 / by the calling capability before the normal approval menu.

Drop all `noise` findings. Record the count for the summary.

### 7. Build report

Reports are written in `{document_output_language}` (English if not configured).

Save to `{planning_artifacts}/spec-sync/reports/{date}-{time}-{sync_scope}.md` (where `{time}` = `HHmm`, e.g. `1430` — prevents overwrite on same-day re-analysis):

```markdown
---
run-id: {date}T{time}Z
scope: {sync_scope}
generated-by: Mira (sng-spec-sync)
foundational-docs: [list of F-IDs analyzed]
---

# Spec Sync Report — {sync_scope}

> {1-2 sentence framing from project-context if available, connecting the findings to project goals.
>  Omit this block entirely if project-context.md was not found.}

## Summary
Breaking: {N} · Emergent: {N} · Drift: {N} (collapsed below) · Unmapped: {U} · Noise: {N} dropped

---

## In-scope divergences

### DD-001 · breaking
**Source:** story-03-02-auth.md → `[Review][Decision]`
**Affects:** `architecture.md` §Auth Strategy
**Project-context conflict:** "stateless by design" principle
**Summary:** Auth migrated to stateful Redis sessions.
**Proposed patch:**
\`\`\`diff
- Authentication: JWT stateless tokens
+ Authentication: Redis-backed sessions (see ADR-007)
\`\`\`
**ADR proposed:** Yes

---

## Drift findings (collapsed — not proposed for consolidation by default)

<details>
<summary>Show {N} drift findings</summary>

### DD-00N · drift
...

</details>

---

## Unmapped findings (require user triage — no catalogued target doc)

These findings were real divergences but the suspected target doc is not in `docs-map.md`. Mira did not pick a default to avoid consolidating into the wrong place.

### DD-00U · {severity}
**Source:** {as usual}
**Suspected target (not in map):** `docs/some-doc.md` §Section
**Summary:** {as usual}
**Patch (provisional — depends on target confirmation):**
\`\`\`diff
...
\`\`\`

---

## Legacy drift (informational — out of current scope)

<details>
<summary>Show {N} legacy findings</summary>
...
</details>
```

### 8. Present to `{user_name}`

**8a. Unmapped findings triage** (runs first whenever `unmapped_count > 0`, regardless of caller). These findings cannot be consolidated without a confirmed target — surface them before anything else:

```
⚠️ {U} finding(s) don't match any doc in your map. Mira won't pick a target on her own.

  DD-00U · {severity}  — {summary}
    Suspected target (not in map): docs/some-doc.md §Section

For each unmapped finding, choose:
  a) Add the suspected target to the doc map (extends docs-map.md, then proceed)
  b) Reassign to an existing F-ID from the map (e.g. F-02)
  c) Skip this finding (record the reason; not consolidated this run)
  d) Drop permanently (write to trace.md ## Omitted (permanent))
```

Process each unmapped finding one by one:
- `a` → ask for confirmation of the path, append to `docs-map.md` (Source: `user-added`), then re-classify the finding as `target_status: mapped`.
- `b` → ask for the F-ID, update the finding's `affects:` and `target_status: mapped`.
- `c` → leave the finding in the report as `target_status: skipped (this run)`; not proposed for consolidation.
- `d` → write a row to `trace.md ## Omitted (permanent)` with source + suspected target.

After all unmapped findings are triaged:
- **Re-save the report** at the same path with updated counts, with reassigned findings now in their proper sections (in-scope / drift / skipped this run).
- **Re-render the summary line** with updated counts (the `Unmapped:` count should now be 0 unless any were left as "skip this run").

**HALT — wait for triage choices before proceeding.**

**8b. Standard presentation.**

**If `{caller}` ∈ {`sync-story`, `sync-epic`, `direct-note`}**: skip this step entirely — return control to the calling capability without menu or HALT.

**If `{caller}` = `standalone`** (Detect Drift invoked directly by the user):

```
📊 Drift analysis complete — {sync_scope}
Breaking: {N} · Emergent: {N} · Drift: {N} (collapsed) · Dropped: {N}
Report: spec-sync/reports/{date}-{time}-{sync_scope}.md

What would you like to do?
  1. [story scope] Sync Story | [epic scope] Sync Epic — consolidate approved findings
  2. Review the full report only — no changes
  3. Back to menu
```

**HALT — wait for `{user_name}`.**

## Output

`{planning_artifacts}/spec-sync/reports/{date}-{sync_scope}.md` — prioritized divergence report with IDs, ready for consolidation via SS or SE.

**DD complete — return to Mira's capability menu or STOP if the user has no further requests.**
