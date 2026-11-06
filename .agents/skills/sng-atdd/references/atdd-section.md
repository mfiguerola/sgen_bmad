# `## ATDD` section template

Insert the block below immediately after `## Tasks & Acceptance` (before `## Implementation Notes` in `bmad-build` specs,
or before `## Spec Change Log` in `bmad-build-auto` specs), never inside `<frozen-after-approval>` or `<intent-contract>`.
Replace every `{…}` placeholder, keep one row per AC, and align the table per the project's markdown conventions.
`bmad-build` and `bmad-build-auto` treat this section as read-only and record test activations in `## Implementation Notes`
(or `## Auto Run Result` in `bmad-build-auto`).

## Normal form

```markdown
## ATDD

Written by `sng-atdd` on {date}, before implementation. Marker: `ATDD red phase ({story_key})`.

Red phase verified: `{command}` → {n} failing at assertion level as planned, then re-skipped; suite green.

| AC  | Evidence            | Level     | Test (file › name)                        | Red reason                   |
| --- | ------------------- | --------- | ----------------------------------------- | ---------------------------- |
| 1   | runtime             | component | `{path/to/file.test.tsx}` › `{test name}` | {why it fails today}         |
| 2   | static              | —         | —                                         | {what proves it instead}     |
| 3   | deferred-to: {key}  | —         | —                                         | {owner and expected proof}   |

Contract stubs: {none | `path` — signature only}.

Notes for development: {missing infrastructure, ordering hints, or "none"}.

Activation rules (`bmad-build` / `bmad-build-auto`): For each `runtime` row, remove the `ATDD red phase ({story_key})` skip in the task that implements its AC, run the test to see it fail, then make it pass. When the last skip in a test file is removed, replace its `ATDD SCAFFOLD` header comment with a permanent description of what the file verifies. Never delete, weaken, or re-skip an ATDD test; keep this `## ATDD` section read-only and log activations in `## Implementation Notes` (or `## Auto Run Result`).
```

## Waiver form

```markdown
## ATDD

ATDD: waived — {owner} — {reason}
```
