# RV — Foundation Review

## Purpose

Cross-document coherence check for the 12 foundation documents. Run this after all required sections have been filled and before declaring Phase 0 reviewed. Detects contradictions, terminology drift, unresolved gaps, and dependency violations between documents.

## When to run

- All 12 documents are Complete (Foundation state: **Ready for RV**) — the normal path
- The user explicitly requests a review while some documents are still incomplete — allowed as a diagnostic, but F0 cannot be closed in this case
- After a foundation document is updated and downstream docs need re-validation

## Procedure

### Step 1 — Completeness pre-check

Apply the **Document Completeness Heuristic** from SKILL.md to all 12 documents. Count required checklist items still `[ ]` and any Skipped sections across all 12.

If any document has incomplete required sections or Skipped sections:

> "**{N}** document(s) have incomplete required sections: {list}. Running RV now will give you a diagnostic picture, but F0 cannot be closed until all 12 are Complete with no Skipped sections. Proceed with diagnostic review?"

**STOP and WAIT.** If the user confirms, continue and mark the report as **DIAGNOSTIC ONLY — F0 not closeable**. If not, stop and recommend **EL** for the incomplete docs.

### Step 2 — Extract key claims per document

For each document, extract the concrete claims that other documents depend on or reference:

| Document | Key claims to extract |
|----------|----------------------|
| 1.vision | Project name, domain, target market, strategic goals, constraints |
| 2.business_rules | Regulatory framework, business invariants, validation rules, key business entities |
| 3.users | Persona names and descriptions, roles and permissions, volume estimates |
| 4.technical_stack | Selected technologies, infrastructure constraints, deployment model |
| 5.data_architecture | Core entities and their definitions, data ownership, retention rules |
| 6.integration_contracts | External systems, integration methods, data flows |
| 7.ux_strategy | UX principles, accessibility commitments, platform targets |
| 8.ui_specification | Design system, component conventions, responsive behavior |
| 9.operational_readiness | Deployment process, rollback plan, monitoring approach |
| 10.quality_assurance | Test coverage targets, QA strategy, acceptance criteria approach |
| 11.security | Auth mechanism, data classification, compliance requirements |
| 12.scope | MVP feature list, explicit exclusions, acceptance criteria |

### Step 3 — Cross-document consistency checks

Run the following checks. Each finding must cite the source document and section, the conflicting document and section, and a quote from each side (≤ 20 words).

#### Check A — Terminology consistency

Identify cases where the same concept is named differently across documents:
- User personas named differently in `3.users.md` vs referenced in `7.ux_strategy.md` or `8.ui_specification.md`
- Business entities named differently in `2.business_rules.md` vs `5.data_architecture.md`
- Tech choices named differently in `4.technical_stack.md` vs `9.operational_readiness.md` or `11.security.md`

Flag: **Terminology drift** — recommend aligning to the term defined in the most authoritative source (usually the document with the most detail).

#### Check B — Scope vs feature contradictions

Compare `12.scope.md §1 In-scope Features` and `§3 Explicit Exclusions` against features implied or mentioned in:
- `7.ux_strategy.md` — UX flows that don't exist in scope
- `8.ui_specification.md` — UI components for features not in scope
- `6.integration_contracts.md` — integrations not mentioned in scope
- `2.business_rules.md` — business rules for excluded features

Flag: **Scope inconsistency** — a document describes behavior for something not in scope, or scope explicitly excludes something another document assumes.

#### Check C — User/role consistency

Compare personas and roles defined in `3.users.md` against references in:
- `2.business_rules.md` — business rules referencing roles
- `7.ux_strategy.md` — user journeys for defined personas
- `8.ui_specification.md` — UI behavior per role
- `11.security.md` — auth/authz per role

Flag: **Role mismatch** — a document references a role or persona not defined in `3.users.md`, or contradicts its permissions.

#### Check D — Technical feasibility signals

Compare technical choices in `4.technical_stack.md` against constraints implied in:
- `1.vision.md §11 Constraints` — technology constraints
- `9.operational_readiness.md` — deployment requirements compatible with stack
- `11.security.md` — security controls compatible with stack
- `6.integration_contracts.md` — integration methods compatible with stack

Flag: **Technical inconsistency** — a document assumes a capability or constraint not supported by the declared stack.

#### Check E — Strategic alignment

Compare claims in `2.business_rules.md`, `3.users.md`, `12.scope.md` against `1.vision.md §4 Strategic Goals` and `§11 Constraints`:
- Does scope align with strategic goals?
- Do user volumes in `3.users.md` match assumptions in `1.vision.md`?
- Do constraints from `1.vision.md` propagate correctly into `4.technical_stack.md` and `12.scope.md`?

Flag: **Strategic misalignment** — downstream docs diverge from the vision's stated goals or constraints.

### Document authority

When two documents conflict on a topic, the following canonical authority applies:

| Topic | Authoritative document |
|-------|------------------------|
| User roles and personas | `3.users.md` |
| What is in / out of scope | `12.scope.md` |
| Technical decisions and stack | `4.technical_stack.md` |
| Business invariants and rules | `2.business_rules.md` |
| Strategic goals and constraints | `1.vision.md` |
| Data entities and ownership | `5.data_architecture.md` |
| External integrations | `6.integration_contracts.md` |
| UX principles | `7.ux_strategy.md` |
| Security controls | `11.security.md` |

When a conflict is found, cite the authoritative document as the correct side and flag the other as the defect.

### Step 4 — Classify and report findings

Classify each finding by severity:

| Severity | Definition |
|----------|------------|
| **Critical** | Direct contradiction — two documents assert incompatible facts. Blocks F0 sign-off. |
| **Major** | Significant terminology drift or scope inconsistency that will cause confusion in the PRD. Should be resolved before Phase 1. |
| **Minor** | Naming inconsistency or missing cross-reference that could be clarified. Acceptable to defer post-PRD. |
| **Informational** | Observation or suggestion that does not affect consistency. |

### Step 5 — Write the report

Write the report to `docs/project/foundation-review.md` (create or overwrite).

Also print it inline.

Report structure:

```markdown
# Foundation Review

**Date:** {YYYY-MM-DD}
**Mode:** {FULL | DIAGNOSTIC ONLY — F0 not closeable}

## Completeness

| Document | Required ✓ | Required ✗ | Skipped | Status |
|----------|------------|------------|---------|--------|
...

## Findings

### Critical findings ({N})
...

### Major findings ({N})
...

### Minor findings ({N})
...

### Informational ({N})
...

## Verdict

{PASS}: All 12 documents Complete, no critical or major findings. **F0 is reviewed and closed.**

{PASS WITH MINORS}: All 12 documents Complete, no critical or major findings, minor findings documented. **F0 is reviewed and closed.** Minor findings should be resolved before the PRD.

{FAIL}: One or more of the following is true: a document has incomplete required sections, a Skipped section exists, or there are critical or major findings. **F0 is not closed.**
```

### Step 6 — Recommend next step

- **PASS or PASS WITH MINORS**: "F0 is reviewed. Foundation is complete and coherent. You may proceed to Phase 1."
- **FAIL due to incomplete docs**: "There are {N} documents with incomplete required sections. Use **EL** to complete them before re-running RV."
- **FAIL due to findings**: "There are {N} critical or major findings. Use **EL** to fix the affected documents, then re-run **RV**."

**STOP and WAIT.**

## Constraints

- **Read-only on the 12 foundation documents.** RV never modifies `1.vision.md` through `12.scope.md`. Fixing findings is the job of **EL**, not RV.
- **`foundation-review.md` is a report artifact, not a foundation document.** RV may create or overwrite it — this is its intended output.
- Every finding must cite both documents with section and a short quote. Findings without evidence are invalid.
- Do not produce partial reports. Run all 5 checks before writing anything.
