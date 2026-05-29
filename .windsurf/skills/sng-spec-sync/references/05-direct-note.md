---
name: direct-note
description: Consolidate a single pattern, decision, convention, or team agreement straight into foundational docs — no story or epic required.
menu-code: DN
---

Communicate with {user_name} in {communication_language}. Write output in {document_output_language}.

# Direct Note

Direct entry point for consolidating a single piece of knowledge the user wants in the specs **right now** — a pattern they discovered, a decision the team just made, a convention that emerged, a do/don't worth recording. Bypasses story/epic scope entirely.

This capability is a thin router. It does not introduce new logic: the analysis runs through DD's direct-note mode and the write runs through SS. Both already handle `{sync_scope} = direct-note`; DN exists so this flow is discoverable from the menu instead of buried as an escape hatch in DD/SS prompts.

## Process

### 1. Capture the note

If the user already provided the note inline (e.g. *"DN: we agreed to always use UUIDv7 for new tables"*), use it directly. Otherwise ask once:

> "What would you like to consolidate? A pattern, a decision, a convention — one sentence is enough, more is welcome."

**HALT — wait for input.**

Set `{direct_note}` = the explicit knowledge captured. Set `{sync_scope}` = `direct-note`.

### 2. Run DD in direct-note mode

Load and follow [`01-detect-drift.md`](01-detect-drift.md) with:
- `{sync_scope}` = `direct-note`
- `{direct_note}` set as above
- `caller` = `direct-note` (suppresses DD §8 standalone menu so control returns here)

DD will:
- Skip §1 artifact loading (no story/epic to scan)
- Skip §2 entirely (no source artifacts)
- Proceed through §3 (load foundational docs), §4 (project context), §5 (analyze — sole source is `{direct_note}`), §6 (classify and assign IDs), §7 (write the report)

Source field for every finding: `direct note from {user_name} ({date})`.

### 3. Approval and write — via SS

Load and follow [`02-sync-story.md`](02-sync-story.md) starting at §2 (approval). Inputs:
- The report DD just generated
- `{sync_scope}` = `direct-note`
- `caller` = `direct-note`

SS will:
- Present the findings with the standard approval menu (a / b / c / d / o)
- On approval, delegate writes to Paige
- Validate, update `trace.md`, finalize

### 4. Finalize

The completion summary comes from SS §5. No additional output here.

## Output

Same artifacts SS produces, with `{sync_scope} = direct-note` instead of a story key:
- Updated foundational docs (approved patches only)
- `{planning_artifacts}/spec-sync/reports/{date}-{time}-direct-note.md`
- `{planning_artifacts}/spec-sync/trace.md` (consumed sources row references the direct-note report as the source)
- ADR (if any approved finding had `adr-proposed: yes`)

**DN complete — return to Mira's capability menu or STOP if the user has no further requests.**
