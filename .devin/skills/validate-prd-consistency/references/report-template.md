# Report Template

Loaded on demand during Step 6. Write the report to `_bmad-output/planning-artifacts/prd-consistency-report.md` (overwrite if it exists) using exactly this structure, and also print it inline so the user can read it without opening a file.

Why this structure: the frontmatter makes the report machine-readable for downstream agents (e.g. `bmad-prd` with the update intent could pick up the `verdict` and the `criticalFindingIds` to drive its edit pass). The body is human-readable, with each finding self-contained (quotes from both sides + actionable fix).

## Template

```markdown
---
report: prd-consistency
prdValidated: <relative path to PRD>
contextRoot: docs/project/
date: <YYYY-MM-DD>
verdict: <Pass | Pass with reservations | Fail>
counts:
  critical: <n>
  major: <n>
  minor: <n>
criticalFindingIds: [<C-01>, <F-02>, ...]   # empty array if none
tier2Status:
  4.technical_stack.md: <filled | unfilled | missing>
  5.data_architecture.md: <filled | unfilled | missing>
  9.operational_readiness.md: <filled | unfilled | missing>
  11.security.md: <filled | unfilled | missing>
---

# PRD Consistency Report

**PRD:** `<path>`
**Context docs (12):** `docs/project/`
**Verdict:** **<Pass | Pass with reservations | Fail>**

## Summary

| Class | Count | Severity |
|---|---|---|
| C — Contradictions | <n> | Critical |
| F — Widening | <n> | Critical |
| G-anchor — Coverage gaps (critical) | <n> | Critical |
| B — Ungrounded claims | <n> | Major |
| G-other — Coverage gaps (non-critical) | <n> | Major |
| D-num — Numeric drift | <n> | Major |
| D-term — Terminology drift | <n> | Minor |
| AP — Anti-patterns | <n> | Minor |

## Critical findings

For each Critical finding, use this block:

> **[C-01] Contradiction — Rate limit value**
> - **PRD** (`prd.md:Functional Requirements > FR-12`): "rate limit of 10 requests/minute per IP"
> - **Source** (`2.business_rules.md:§3.3 AI Chatbot - Rate Limiting`): "5 requests per minute per IP, with a daily ceiling of 50"
> - **Mismatch:** PRD doubles the per-minute limit and omits the daily ceiling.
> - **Fix:** Align FR-12 to 5 req/min + daily 50, or escalate to product owner if the change is intentional.

(...one block per Critical finding, ordered by ID...)

## Major findings

(... same block shape as Critical, ordered by ID ...)

## Minor findings

May be presented as a table for compactness:

| ID | Class | PRD location | Source location | Mismatch | Fix |
|---|---|---|---|---|---|
| D-term-01 | Terminology drift | `prd.md:§Users` | `3.users.md:§1` | "external visitor" vs "External B2B Prospect" | Rename in PRD to match canonical term |

## Anchor coverage matrix

A row per anchor item from `references/anchor-map.md` §2. Use ✅ / ⚠️ / ❌ to mark presence.

| Anchor item (context) | Present in PRD? | Note |
|---|---|---|
| KPI: WAU ≥ X (`1.vision.md:§5`) | ✅ | Reflected in PRD §Success Criteria |
| Persona: External B2B Prospect (`3.users.md:§1`) | ⚠️ | Mentioned but described differently — see D-term-01 |
| Exclusion: payment processing (`12.scope.md:§3`) | ❌ | Missing from PRD Out-of-Scope — see G-anchor-02 |
| Integration: AWS SES (`6.integration_contracts.md:§3`) | ✅ | |
| Invariant: prompt-injection blocking (`2.business_rules.md:§2.1`) | ❌ | Missing — see G-anchor-03 |
| ...one row per anchor item, no skipping... | | |

## Staleness signals

- PRD git mtime: `<ISO date>`
- Context docs newer than PRD: `<list any with mtime > PRD mtime, or "none">`
- PRD frontmatter `inputDocuments` matches current `docs/project/`: ✅ / ❌ (if ❌, list the diff)

## Required actions

Only when verdict is **Fail** or **Pass with reservations**. Order by impact: every Critical first, then Major. Each line links a finding to the concrete fix.

> ❌ **[C-01]** Reconcile rate limit in FR-12 with `2.business_rules.md:§3.3` → choose the canonical value, update PRD.
> ❌ **[G-anchor-02]** Add explicit exclusion of payment processing to PRD Out-of-Scope, mirroring `12.scope.md:§3`.
> ⚠️ **[B-04]** PRD claims "GDPR-compliant audit log" with no source → add to `11.security.md` if intended, or remove from PRD.
> (...one line per Critical and Major finding...)

## Notes for downstream agents

If `verdict` is `Fail`, the recommended next step is `bmad-prd` with the update intent, driven by the `criticalFindingIds` array in the frontmatter. Do not proceed to `bmad-create-epics-and-stories` until the verdict is `Pass` or `Pass with reservations` and the user has acknowledged the remaining Major findings.
```

## Tone and style for the body

- Cite, do not paraphrase. Every finding carries actual quotes (≤ 25 words each side).
- No filler. No "as you can see", no "it appears that". Just the mismatch and the fix.
- Match the language of the PRD and context docs (English in this project).
- Do not narrate the run ("I checked X, then I checked Y") — the report is the artifact, not a transcript.
