# Recovery Rule

> Load this when recovering state from disk or Engram.

## RECOVERY RULE

Hierarchy — first available source wins:

1. **`{disk_state}` available** (script ran successfully at step 3 of SESSION START) → use `{disk_state}.phase` and `{disk_state}.blocked` as the active phase. Cross-reference Engram for semantic context (user approvals, decisions made).
2. **`{disk_state}` null + Engram available** → `mem_search(query: "session/estado", project: {proyecto})` → `mem_get_observation(id)`.
3. **Both unavailable** → read `_bmad-output/planning-artifacts/` and `_bmad-output/implementation-artifacts/` to infer the active phase from present artifacts.
4. **No artifacts** → inform `{usuario}` that no recoverable state exists and ask which phase to start from.

If the recovered state contradicts the artifacts on disk, trust the disk — it is the source of truth. Update Engram with the actual state found.
