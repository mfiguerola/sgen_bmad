---
name: sync-status
description: Show what's pending sync — done-but-unsynced stories, sync history, doc map freshness, and a recommended next step
menu-code: ST
---

Communicate with {user_name} in {communication_language}.

# Sync Status

Quick orientation check. No analysis, no writes, no HALTs. Answers: "is there anything to do here?" and "where do things stand since the last sync?"

## Process

### 1. Story sync status + history

Run the prepass script. Pass `--implementation-artifacts` so unresolved keys (sprint-status references a story file that doesn't exist on disk) are surfaced separately, and the script can return the trace history alongside.

```bash
python3 {skill-root}/scripts/prepass-sync-status.py \
  --sprint-status "{implementation_artifacts}/sprint-status.yaml" \
  --implementation-artifacts "{implementation_artifacts}" \
  --trace "{planning_artifacts}/spec-sync/trace.md"
```

(Omit `--trace` if `trace.md` does not exist.)

If `sprint-status.yaml` is not found: note it in the output as "sprint status not available" and continue with whatever the script returned (trace history may still be usable).

The script returns (relevant fields for ST):
```json
{
  "unsynced": ["story-key", ...],
  "unsynced_resolved": [{"key": "...", "path": "..."|null}, ...],
  "unsynced_unresolved": ["key", ...],
  "unsynced_ambiguous": [{"key": "...", "candidates": [...]}, ...],
  "trace_present": true|false,
  "trace_history": [{"run_id": "...", "scope": "...", "source": "...", "sections": "..."}, ...],
  "last_sync_run_id": "YYYY-MM-DDThhmmZ"|absent,
  "last_sync_per_scope": {"scope": "run-id", ...}
}
```

**Run-id format**: `YYYY-MM-DDThhmmZ` (per the trace convention written by SS/SE). Parse the date portion (`YYYY-MM-DD`) to compute days-since.

### 2. Doc map status

Use `docs-map.md` already loaded at activation:
- Not present → "Doc map not created yet"
- Present → extract `last-updated` from frontmatter and count rows in the table

Compute days since `last-updated` using today's date (`{date}`).

### 3. Render dashboard

Build the dashboard in this order, omitting blocks that have no data (e.g. no `last_sync_run_id` ⇒ skip the "Last sync" line).

```
📊 Spec sync status — {project_name}

Stories
  Done and not yet synced:  {N}  → {key1}, {key2}, ...   (or "none — all caught up ✓")
  ⚠️ Unresolved keys:        {keys joined with comma}    (only if unsynced_unresolved non-empty)
  ⚠️ Ambiguous keys:         {keys joined with comma}    (only if unsynced_ambiguous non-empty)

Sync history
  Last sync:                {last_sync_run_id} ({days_since} days ago)   (only if trace_present)
  Total syncs recorded:     {len(trace_history)}
  Recent activity:                                                       (last up to 5 rows, most-recent-first)
    · {run_id}  {scope}                                                  (omit source/sections — keep terse)
    · ...

Doc map
  {N} foundational docs · last updated {X} days ago  (or "not created yet → run MD first")

Recommended next step:
  {context-aware recommendation — see rules below}
```

**Formatting notes:**
- "Last sync" line: parse the date from `last_sync_run_id` (chars 0-9 → `YYYY-MM-DD`) and compute `({date} - parsed_date).days` as `days_since`. If 0, print "today". If 1, print "yesterday". Otherwise "{N} days ago".
- "Recent activity": cap at 5 most-recent rows. Use the `trace_history` list as already-sorted (most-recent first). One per line, scope only — no source/sections clutter.
- Unresolved / ambiguous warnings: include them only when the corresponding array is non-empty. They are advisory — do not HALT.

**Recommendation rules** (pick the first that applies):

| Condition | Recommendation |
|-----------|----------------|
| Doc map not created | → Run **MD** to map your foundational docs — required before DD/SS/SE |
| `unsynced_unresolved` non-empty | → ⚠️ {N} story keys in `sprint-status.yaml` don't map to files in `{implementation_artifacts}` — check naming before running SS/SE |
| Doc map stale (> 7 days) | → Consider refreshing the doc map with **MD** before syncing |
| Unsynced stories > 0 | → Run **SS** for `{most-recent-unsynced-key}` to close the loop |
| `last_sync_per_scope` shows an epic with stories synced individually but no epic-scope row, and the epic is `done` in sprint-status | → Consider running **SE** to capture epic-level emergent decisions from the retrospective |
| Everything current | → All caught up. Run **DD** anytime to analyze ad-hoc artifacts, or use Direct Note to consolidate a pattern. |

**ST complete — return to Mira's capability menu.**
