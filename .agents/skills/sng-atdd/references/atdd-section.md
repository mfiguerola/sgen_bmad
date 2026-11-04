# `## ATDD` section template

Insert the block below immediately after `## Acceptance Criteria`. Replace every `{…}` placeholder, keep one row per
AC, and align the table per the project's markdown conventions. `bmad-build` treats this section as read-only and
records test activations in its completion notes.

## Normal form

```markdown
## ATDD

Written by `sng-atdd` on {date}, before implementation. Marker: `ATDD red phase (Story {story_key})`.

Red phase verified: `{command}` → {n} failing at assertion level as planned, then re-skipped; suite green.

| AC  | Evidence            | Level     | Test (file › name)                        | Red reason                   |
| --- | ------------------- | --------- | ----------------------------------------- | ---------------------------- |
| 1   | runtime             | component | `{path/to/file.test.tsx}` › `{test name}` | {why it fails today}         |
| 2   | static              | —         | —                                         | {what proves it instead}     |
| 3   | deferred-to: {key}  | —         | —                                         | {owner and expected proof}   |

Contract stubs: {none | `path` — signature only}.

Notes for development: {missing infrastructure, ordering hints, or "none"}.
```

## Waiver form

```markdown
## ATDD

ATDD: waived — {owner} — {reason}
```
