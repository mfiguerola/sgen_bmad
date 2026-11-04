---
name: validate-prd-consistency
description: Cross-validate a BMad PRD against the 12 project context documents in docs/project/, detecting contradictions, ungrounded claims, scope conflicts, and coverage gaps. Use this whenever the user asks to validate, review, audit, sanity-check, or check consistency of the PRD — including phrases like "valida el PRD", "comprueba que el PRD no contradiga los docs de contexto", "is the PRD aligned with project docs?", "audit the PRD against business rules", or after the PRD is generated, edited, or about to be handed off to engineering. Trigger even if the user only mentions "PRD" together with "consistency", "alignment", "drift", "contradictions", or any of the file names under docs/project/ (vision, business_rules, users, technical_stack, data_architecture, integration_contracts, ux_strategy, ui_specification, operational_readiness, quality_assurance, security, scope).
---

# Validate PRD Consistency

Cross-document validator for the SGEN/BMad customization. The 12 documents under `docs/project/` are the **single source of truth**. The PRD is a derivative artifact and must remain consistent with them.

## What this skill does (and what it doesn't)

This skill **does**: detect contradictions, ungrounded claims, scope conflicts, terminology drift, and coverage gaps between the PRD and the 12 context documents.

This skill **does not**: review PRD structure or AI-readiness in isolation (use `/review-prd` for that), nor run BMad's internal PRD checks like density, SMART, or completeness (use `bmad-prd` with the validate intent for that). When the PRD has just been generated or edited, the natural sequence is `bmad-prd` validate → this skill → `bmad-prd` update to fix findings.

## Operating principle

The context documents are authoritative. Any factual difference is a **PRD defect** by default, unless the user states otherwise. The PRD may *narrow* the context (e.g. select an MVP subset) but must not *widen* or *redefine* it without explicit justification. Why this default: the PRD is regenerated from the context docs in BMad's flow, so the source of truth lives in `docs/project/`.

## Document tiers

Not all 12 context documents carry the same weight during validation. They are split into two tiers based on when they are expected to be completed relative to the PRD:

### Tier 1 — Strict (must be completed before the PRD)

`1.vision.md`, `2.business_rules.md`, `3.users.md`, `6.integration_contracts.md`, `7.ux_strategy.md`, `8.ui_specification.md`, `10.quality_assurance.md`, `12.scope.md`

These documents provide foundational context that the PRD depends on. Findings against Tier 1 docs always use the standard severity rubric.

### Tier 2 — Conditional (may be completed before or after the PRD)

`4.technical_stack.md`, `5.data_architecture.md`, `9.operational_readiness.md`, `11.security.md`

These documents can be completed before the PRD if technical agreements have been reached with the client. Otherwise, they are filled in after the PRD when BMad generates the architecture file.

**Tier 2 validation rule:**

- If a Tier 2 document is **substantively filled** (has real content beyond headings and boilerplate — use the document's own checklist as signal: if ≥ 50% of checklist items are marked `[x]`, treat it as filled), apply **strict validation** identical to Tier 1.
- If a Tier 2 document is **not yet filled** (mostly empty sections, placeholder text, or < 50% checklist completion), **downgrade all findings** sourced from that document by one severity tier: Critical → Major, Major → Minor, Minor → Informational (skip). Coverage gaps (G-anchor, G-other) sourced exclusively from an unfilled Tier 2 doc are skipped entirely.

This ensures the skill does not penalize the PRD for content that legitimately does not exist yet, while still catching real contradictions when the documents are filled.

## Inputs

Resolution order (apply the first that exists):

1. Path arguments provided by the user.
2. `_bmad-output/planning-artifacts/prd.md` (default).
3. The most recently modified `prd*.md` under `_bmad-output/planning-artifacts/`.

For context documents, default to `docs/project/`. The canonical 12 are: `1.vision.md`, `2.business_rules.md`, `3.users.md`, `4.technical_stack.md`, `5.data_architecture.md`, `6.integration_contracts.md`, `7.ux_strategy.md`, `8.ui_specification.md`, `9.operational_readiness.md`, `10.quality_assurance.md`, `11.security.md`, `12.scope.md`.

If any Tier 1 document is missing, **stop and report** — partial validation produces misleading results. If a Tier 2 document is missing, note it in the report as "not yet available" and proceed with the remaining documents.

Also capture (read-only, for staleness signals):
- `git log -1 --format=%cI -- <file>` for PRD and each context doc.
- The PRD frontmatter `inputDocuments` field.

## Procedure

Run steps 1 → 6 in order. Do not pause for user input — produce the report and let the user act on it.

### Step 1 — Load, section-index, and classify tiers

For each document, build an index of section headers (H1/H2/H3) → byte ranges. Keep this in working memory. Every finding must be cited with `<file>:<section>` plus a short quote (≤ 25 words) from each side.

For each **Tier 2** document (`4.technical_stack.md`, `5.data_architecture.md`, `9.operational_readiness.md`, `11.security.md`), determine its **fill status**:

1. Locate the document's `## Checklist` section (present at the end of every context doc).
2. Count `[x]` (completed) vs `[ ]` (incomplete) items.
3. If ≥ 50% are `[x]`, mark the document as `filled` → strict validation applies.
4. If < 50% are `[x]` or no checklist exists, mark as `unfilled` → lenient validation applies (see *Document tiers* section above).

Record the fill status per Tier 2 doc in the report's metadata section.

### Step 2 — Anchor mapping

Each PRD claim is checked against the section authoritative for it. **Read `references/anchor-map.md` now** — it contains the topic → source mapping and the list of anchor items the PRD must reflect (used in Step 4).

Why a separate file: the map is a dense lookup table that you only need once you start cross-checking, so it's a natural fit for on-demand loading.

If the PRD asserts something whose anchor is **not** in the map, treat it as **ungrounded** (Step 3, Class B).

### Step 3 — Per-claim cross-check

Walk the PRD section by section. For every concrete assertion (a name, number, rule, list item, state machine), classify:

- **A. Aligned** — matches the source. Skip silently.
- **B. Ungrounded** — no corresponding statement in any context doc.
- **C. Contradiction** — direct conflict with a specific context-doc statement.
- **D. Paraphrase drift** — same intent, different terminology or rounded numbers (e.g., "≈ 100" vs the doc's exact `120`).
- **E. Narrowing (allowed)** — PRD scopes down (e.g., picks a subset for MVP). Record but do not flag, unless `12.scope.md` disallows.
- **F. Widening (not allowed)** — PRD adds scope, features, integrations, or entities not present in any context doc.

For every B / C / D / F finding, capture:
- Exact PRD quote with `prd.md:<section>`.
- Exact context quote with `<file>:<section>` (or "no anchor found" for class B).
- One-line explanation of the mismatch.

**Tier-aware severity:** After classifying a finding, check whether the source document is a Tier 2 doc marked as `unfilled` in Step 1. If so, downgrade the finding's severity by one tier (see *Document tiers* and `references/severity-rubric.md`). Tag the finding with `[Tier 2 — lenient]` in the report.

### Step 4 — Reverse coverage check

The forward pass (Step 3) catches PRD-side defects. The reverse pass catches missing content: walk each anchor item listed in `references/anchor-map.md` (KPIs, personas, scope exclusions, entities, integrations, authn mechanism, invariants, SLAs) and verify it appears in the PRD. Anchor item missing → **G. Coverage gap**.

**Tier-aware rule:** Skip coverage-gap checks for anchor items sourced exclusively from a Tier 2 document marked as `unfilled`. If the anchor item is sourced from both a Tier 1 and a Tier 2 doc, apply the Tier 1 check only.

### Step 5 — Anti-pattern sweep

Flag any of:

- **Numeric rounding**: PRD says "fast", "≈", "around N" while the context doc has an exact figure.
- **Vague verb over precise rule**: "supports rate limiting" in PRD where `2.business_rules.md §3` has explicit thresholds and decision tables.
- **TBD / placeholder / "see context doc"**: the PRD must be self-contained; cross-references that defer content are defects.
- **Stale frontmatter**: PRD frontmatter `inputDocuments` does not match the current 12 files.
- **Staleness skew**: any context doc's git mtime is *newer* than the PRD's mtime → the PRD may be out of date relative to a recent context update. Report which docs.

### Step 6 — Classify, decide verdict, write report

**Read `references/severity-rubric.md`** for the severity table and the verdict thresholds — apply them as written, do not improvise severities.

**Read `references/report-template.md`** for the exact output structure.

Write the report to `_bmad-output/planning-artifacts/prd-consistency-report.md` (overwrite if it exists) and also print it inline so the user sees it without opening a file.

## Execution notes

- **Read-only.** Never modify the PRD or context documents during validation.
- **Quote, don't paraphrase.** Every finding must carry the actual sentence from each side, with file + section anchor. Without quotes the finding is unactionable.
- **Be specific about location.** `prd.md:Functional Requirements > FR-12` is acceptable; `prd.md` alone is not.
- **For large PRDs (>1500 lines), parallelize Step 3.** Spawn one Explore subagent per context document (12 in parallel), each scoped to: "find every claim in the PRD that should be cross-checked against `<file>` and report A/B/C/D/E/F findings". Aggregate before Step 4. This avoids burning the main context on full-text cross-reads.
- **Output language:** match the language of the PRD and context docs (English in this project).
- **Do not pause for user confirmation mid-run** — the value is the full report.
