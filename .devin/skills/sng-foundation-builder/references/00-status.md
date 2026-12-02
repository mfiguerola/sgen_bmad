# ST — Foundation Status

## Purpose

Scan the 12 foundation documents in `docs/project/` and produce a clear status report: which docs are scaffold, which are in-progress, and which are complete. Then recommend the next document to work on based on the dependency order.

## Procedure

### Step 1 — Scan all 12 documents

For each of the 12 documents, read the file and apply the **Document Completeness Heuristic** defined in `SKILL.md` (canonical definition — do not reinterpret it here):

- **Scaffold**: dominated by instructional blockquotes and `_e.g., ...` examples; no project-specific content; all required checklist items `[ ]`
- **In-progress**: at least one `[REQUIRED]` section has real project-specific content; at least one required checklist item still `[ ]`
- **Skipped section**: a `[REQUIRED]` section explicitly skipped, marked with `> _Skipped on {YYYY-MM-DD}...`; checklist item left `[ ]`; counts as incomplete
- **Complete**: all required checklist items `[x]`; required sections have substantive project-specific content

### Step 2 — Build the status table

Output a table with the following columns:

| # | Document | Status | Required ✓ | Required ✗ | Next action |
|---|----------|--------|------------|------------|-------------|

- **Required ✓**: count of `[x]` items in the required section of the checklist
- **Required ✗**: count of `[ ]` items in the required section of the checklist
- **Next action**: `EL {doc-number}` if in-progress or scaffold, `—` if complete

### Step 3 — Dependency readiness

After the table, show which documents are **unblocked** (all their prerequisites have required sections filled) versus **blocked** (at least one prerequisite is still scaffold).

Use this dependency map (from SKILL.md):

```
1.vision                → unblocked always
2.business_rules        → requires: 1
3.users                 → requires: 1
12.scope                → requires: 1, 2, 3
7.ux_strategy           → requires: 3
8.ui_specification      → requires: 7
4.technical_stack       → requires: 1, 2
5.data_architecture     → requires: 3, 4
6.integration_contracts → requires: 4, 5
9.operational_readiness → requires: 4, 6
10.quality_assurance    → requires: 1, 2, 4, 12
11.security             → requires: 4, 5, 6
```

### Step 4 — Foundation state and recommendation

Evaluate and report the **Foundation State** (canonical definition in SKILL.md):

| Condition | State |
|-----------|-------|
| All 12 docs are Scaffold | **Not started** |
| At least one In-progress or Complete, but not all 12 Complete | **In progress** |
| All 12 docs are Complete, no Skipped sections | **Ready for RV** |

Then recommend:

- **Not started** or **In progress**: "Next: **EL {N}** — {doc-name} is the next unblocked document with required sections pending."
- **Ready for RV**: "All 12 documents are complete. Run **RV** to validate coherence and close Phase 0."

ST never suggests advancing to the next phase. ST only reports state and recommends the next document or RV.

### Step 5 — STOP and offer next step

Ask the user:

> "Which document would you like to work on? Say **EL {number}** to start a specific doc, or I'll begin with the recommended one."

Do not proceed automatically. Wait for user input.

## Output format example

```
## Foundation Status — In progress

| # | Document | Status | Required ✓ | Required ✗ | Next action |
|---|----------|--------|------------|------------|-------------|
| 1 | vision.md | ✅ Complete | 7/7 | 0 | — |
| 2 | business_rules.md | 🔶 In-progress | 3/6 | 3 | EL 2 |
| 3 | users.md | ⬜ Scaffold | 0/5 | 5 | EL 3 |
...

## Dependency readiness

**Unblocked:** 1, 2, 3 (1 complete → 2 and 3 can proceed)
**Blocked:** 12, 7, 8 (require 2 and 3 to be complete first)

## Recommendation

→ **EL 2** (business_rules.md — in-progress, 3 required sections remaining).
```
