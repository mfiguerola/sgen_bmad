# Severity Rubric and Verdict Criteria

Loaded on demand during Step 6. Apply this rubric exactly — do not invent severities.

## Severity table

| Class | Description | Severity |
|---|---|---|
| **C** — Contradiction | Direct factual conflict between PRD and a context doc (different number, different name, different rule). | **Critical** |
| **F** — Widening | PRD adds scope, features, integrations, entities, or roles not present in any context doc. | **Critical** |
| **G-anchor** — Coverage gap on critical anchor | PRD missing a KPI target, persona, scope exclusion, business invariant, integration, authentication mechanism, or authorization matrix entry that a context doc requires. | **Critical** |
| **B** — Ungrounded claim | A PRD assertion with no traceable source in any context doc, but not directly contradicting one. | **Major** |
| **G-other** — Coverage gap (non-critical) | PRD missing a context-doc anchor that is not on the critical list (e.g. a runbook, a content tone guideline). | **Major** |
| **D-num** — Paraphrase drift on a numeric value | Same metric, different precision: PRD says "≈ 100" while the context doc says `120`. | **Major** |
| **D-term** — Paraphrase drift on terminology | Same concept, different name (e.g. "B2B Prospect" vs "external visitor"). | **Minor** |
| **AP** — Anti-pattern | TBD/placeholder, vague verb where context has a precise rule, stale frontmatter, staleness skew. | **Minor** |

Why these tiers: Critical findings block downstream work — implementation built on contradictions or with widened scope diverges from the source of truth. Major findings degrade trust in the PRD but don't block. Minor findings are cleanups.

## Verdict thresholds

After classifying every finding, apply:

- **Pass** — 0 Critical and ≤ 3 Major.
- **Pass with reservations** — 0 Critical and 4–10 Major.
- **Fail** — any Critical, **or** > 10 Major.

A single Critical finding is enough to fail the validation. This matches BMad's posture: a contradiction with the source of truth is not a "warning to track", it's a defect to fix before development starts.

## Tier 2 conditional strictness

Context documents are split into two tiers (see SKILL.md *Document tiers*). This affects severity assignment:

### Tier 1 — Strict (always)

`1.vision.md`, `2.business_rules.md`, `3.users.md`, `6.integration_contracts.md`, `7.ux_strategy.md`, `8.ui_specification.md`, `10.quality_assurance.md`, `12.scope.md`

Apply the severity table above as-is. No exceptions.

### Tier 2 — Conditional

`4.technical_stack.md`, `5.data_architecture.md`, `9.operational_readiness.md`, `11.security.md`

| Tier 2 doc fill status | Severity treatment |
|---|---|
| **Filled** (≥ 50% checklist `[x]`) | Same as Tier 1 — full severity table applies |
| **Unfilled** (< 50% checklist `[x]`) | Downgrade by one tier: Critical → Major, Major → Minor, Minor → Informational (skip). Coverage gaps (G-anchor, G-other) sourced exclusively from unfilled Tier 2 docs are skipped entirely. |

Rationale: Tier 2 documents may legitimately not exist yet when the PRD is created — they can be filled after the PRD during the architecture phase. Penalizing the PRD for content that doesn't exist yet produces noise. However, once a Tier 2 doc is filled, it becomes authoritative and must be respected.

### How to tag in the report

Findings affected by Tier 2 leniency must be tagged `[Tier 2 — lenient]` and include the source doc's fill status (e.g. "4.technical_stack.md: unfilled, 8/16 checklist items incomplete"). This makes the downgrade transparent and auditable.

## Tie-breakers and edge cases

- A finding could fit multiple classes (e.g. ungrounded *and* widened). Pick the most severe class and note the secondary class in the explanation.
- "Narrowing" (class E in Step 3) is **not** a finding — do not log it unless `12.scope.md` explicitly forbids the narrowing in question.
- If the user has annotated the PRD with explicit override rationale (e.g., "intentional change vs business_rules.md §3.3 — see ADR-005"), downgrade by one tier (Critical → Major, Major → Minor) but still report.
- Do not aggregate counts across classes when assessing severity — five Minor findings do not become one Major.

## Reporting note

Every finding gets an ID like `C-01`, `F-02`, `G-anchor-03`, `B-04`, etc. IDs are stable within a single report and used in the "Required actions" section to link a finding to the action that resolves it.
