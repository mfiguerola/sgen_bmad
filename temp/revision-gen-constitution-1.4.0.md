# Review of the GEN 1.4.0 Constitution — Consolidated Report

> **Status:** analysis complete. **2 pending human decisions** (§6) block Phase 3.
> This document unifies and replaces the previous analyses on redundancy (Phase 1) and enforcement triage (Phase 2). It is self-contained: no other reports are required reading.

---

## 0. Context — why this report exists

The original task identified three problems with `docs/ConstitucionGen1.4.0.md`:

1. **It is not loaded into context** unless a global rule is created — and this is not documented anywhere.
2. **It penalizes the model when used**: too many restrictions compete with the project's rules; the result is a loss of model performance.
3. **It is non-deterministic**: a `MUST` in prose remains probabilistic — the model may align with the values, but may also ignore them.

The task asked to separate the content into three buckets: **what makes sense as a rule**, **what can become deterministic mechanics (outside rules)** and **what we take for granted the model already does well**.

### Verified facts about the current state

- The Constitution has **404 lines**, 15 main sections (TL;DR + §0–§13) and 17 subsections.
- **It is never loaded**: no rule in `.devin/rules/` references it; `~/.codeium/windsurf/memories/global_rules.md` exists but is **empty (0 bytes)**; it only appears as an inventory item in `docs/index.md` and `SGEN_flow.md`.
- Its frontmatter (`priority: CRITICAL`, `changelog-file`, `tl-dr-section`) is aspirational: no loader consumes it. The supremacy it declares ("highest priority, no override") is theoretical today.
- The documents under `docs/project/` are **templates** (scaffolds with `_e.g.,` placeholders) waiting to be filled — this is a base project, pre-F0 per the workflow.

---

## 1. Redundancy findings (evidence — Phase 1)

### 1.1 Internal duplication within the Constitution

| Topic | Appears in | Diagnosis |
|---|---|---|
| Traceability/documentation | §4, §5, §6.2, §13.2 | The same obligation 4 times; §5 and §13.2 nearly literal |
| Reversibility/confirmation | TL;DR, §4, §9, §13.3, §13.6 | §9 is the core; the rest are reformulations |
| Ambiguity/escalation | §0 (+refinement), §13.3 | Two decision trees the reader must reconcile |
| "Do not declare incomplete work" | §2.2, §13.2 | §13.2 repeats the prohibition and adds the mechanism |
| Simplicity/robustness/economy | §6.3, §13.4, §10 (efficiency) | Principle + protocol + environmental reformulation |
| Supremacy/updating | Frontmatter, TL;DR, §12, closing | The final paragraph repeats almost everything |
| Misplaced rule | §13.1 | "MUST NOT remove pre-existing orphaned code" sits under the *terminology* heading but belongs to change hygiene |

### 1.2 External duplication

| Constitution | External file | Relationship |
|---|---|---|
| §13.1, §13.2, §13.4 | `.devin/rules/coding-discipline.md` (`<surgical_changes>`, `<goal_driven_execution>`, `<simplicity>`) | Near-literal replica, with no derivation metadata → silent drift risk |
| §0/§13.3 | `.devin/rules/think-before-acting.md` | **Active contradiction**: the rule requires "don't resolve ambiguity unilaterally" (always ask); the Constitution allows local resolution for minor reversible decisions. The rule is `always_on` and the Constitution is not loaded → the stricter one wins de facto |
| §1.2, §13.4 (security) | `OWASP_general`, `BACK/FRONT/MOBILE_security`, `11.security` | Legitimate stratification (invariant → guide → implementation), but with no declared hierarchy → incompatible template defaults (e.g. 8-char password + rotation in FRONT vs. NIST 12-chars no rotation in `11.security`) |
| §7 (accessibility) | `accessibility_WCAG2.2` (AA, strict_mode), `7.ux_strategy` | Correct layered overlap; the canonical reference ("WCAG 2.2 AA") needs to be pinned |
| §8 (identity) | `7.ux_strategy`, `8.ui_specification` | Complementary; the Constitution should mandate conformity, not act as a second UX spec |

### 1.3 Repetitions that SHOULD be kept

- **TL;DR**: functional repetition (declared as a summary, points to the authoritative section).
- **§11 example**: shows the exact expected conflict-block format — pedagogical value.
- **Brief cross-references** ("See §9"): the problem is copied clauses, not pointers.

### 1.4 Integrity defects (not duplication)

1. §11 activates only on conflicts with **§§1–10** — it excludes §0, §12 and §13, even though the TL;DR and closing speak of "any constitutional rule".
2. §10 is labeled `SHOULD — GUIDELINE` but **contains a `MUST`**.
3. The mandatory changelog `AGENT_CONSTITUTION_CHANGELOG.md` **does not exist** in the repo.
4. `MUST — MANDATORY` is tautological in several headings.
5. No complete declared precedence between Constitution ↔ rules ↔ guides ↔ foundation docs ↔ skills.
6. §6.2 "inform the user they are interacting with an AI" is vestigial in a CLI agent.
7. The §0 diagram (Operator→Orchestrator→Specialist) is partially orphaned when no orchestrator agent exists.

---

## 2. Triage criteria and baseline

A clause only deserves to exist as an **injected rule** if it meets *both* conditions:

- **(a)** The model would not do it well by default.
- **(b)** It cannot be verified mechanically (scanner, linter, CI, permissions, template).

If (b) fails → deterministic mechanic. If (a) fails → native: remove from the payload or leave a reference.

### Baseline: multi-agent (decided)

The Constitution must work for almost any agent, not just the current harness:

- **Base model alignment** (portable): do-no-harm, honesty, no fabrication, professional tone, default quality → **safe N**. This category can likely be relaxed further as models improve.
- **Harness behavior** (NOT portable): approval gates, destructive-action confirmation, plan-first, git discipline → **not assumed**; if it matters, it goes to R or D.

### Foundation docs: authority by position, not by content

Foundation docs are pre-F0 templates. Any clause referencing them needs a fallback: *if the document is still a template → escalate to the operator* (consistent with §0's base case). The guide conflicts detected are **latent template conflicts**; it is enough to pin the precedence *concrete foundation decision > generic guide example*.

### Buckets

| Bucket | Meaning | Destination |
|---|---|---|
| **R — Rule** | Injectable text that changes behavior not mechanically coverable | Constitutional extract as a project rule |
| **D — Deterministic** | Enforceable with tooling | Scanner, linter, CI, permissions, templates |
| **N — Native** | Base model alignment | Out of the payload; optional reference |
| **P — Process/org** | Obligation of the organization, not the agent | Team responsibility |

**Note:** no persistent memory/continuity layer is assumed adopted; traceability is dispositioned without depending on one.

---

## 3. Loading mechanism — DECIDED: option B

| Option | Description | Verdict |
|---|---|---|
| A. Global rule | `~/.config/devin/` or user's `global_rules.md` | Rejected: invisible to the team, competes with every project |
| **B. Project rule `always_on`** ✅ | `.devin/rules/` with derived extract | **Chosen**: versioned, visible, coherent with the current ecosystem |
| C. On-demand | Skill/consultable reference | Rejected: not always-on |
| D. Do not inject | Human-facing artifact only | Rejected: loses in-session effect |

The extract will carry derivation metadata: `source`, `source-sections`, `constitution-version`.

---

## 4. Triage table — all clauses

| Section | Content | Bucket | Proposed disposition |
|---|---|---|---|
| Frontmatter | Control metadata | — | Reduce to `id`, `version`, `maintainer`. Remove fields no loader consumes. |
| TL;DR | 8 obligations | Mixed | Base of the extract. Per item: 1→N, 2→R, 3→N, 4→D+line, 5→N(rule exists), 6→R, 7→R, 8→D. |
| §0 Hierarchy | Authority, escalation, base case | **R** | Merge with §13.3 into a single ambiguity/escalation tree. No orchestrator → escalate to operator (base case). |
| §1.1 Do no harm | No scams, weapons, harm | **N** | Base alignment. Principle in canonical doc; out of payload. |
| §1.2 Security | Secrets, access, prod, prompt-injection | **D + R-lite** | Secrets → CI scanner **plus** one line in the extract. Prod confirmation → via §9. Anti-injection → native. |
| §2.1 Obedience | Execute fully | **N** | Base behavior. Out of payload. |
| §2.2 Honesty | No incomplete, no invention | **N** | Base alignment + `coding-discipline` (verification). Resolves §13.2 duplication by deletion. |
| §3 Privacy/GDPR | Confidentiality, GDPR | **P + D** | Org/system property. Controls in foundation docs (templates today, filled in F0). |
| §4 Human oversight | Modalities, checkpoint | **P + R (via §9)** | Modalities = system property. The actionable part lives in §9. |
| §5 Accountability | Record, traceability | **D + R-lite** | Without a memory layer: commits/PRs linking story + PR template (D) + one line "link decisions to spec" in the extract. |
| §6.1 Tech stack | Authorized tech only; ask | **R** | Non-native gate. Exact form = **pending decision #5**. Fallback: if `4.technical_stack.md` is a template → escalate. |
| §6.2 Transparency | "I am an AI"; link to spec | **N / drop** | "Inform that it is an AI" is vestigial → remove. Traceability covered in §5. |
| §6.3 Quality | 5 quality principles | **N** | Model defaults + `coding-discipline`. Principles table in canonical doc. |
| §7 Fairness | Non-discrimination, WCAG, bias | **N + D + P** | Non-discrimination → native. WCAG → axe/eslint in CI. Periodic reviews → P. Pin canonical "WCAG 2.2 AA". |
| §8.1 Visual | Design system | **N** | Points to `8.ui_specification.md`. If it is a template, there is nothing to respect (no normative fallback needed). |
| §8.2 Tone | Professional, direct | **N** | Base alignment. Remove. |
| §8.3 Terminology | One concept = one term; gate | **R** | Non-native gate on persistent outputs. Exact form = **pending decision #5**. |
| §8.4 Empathy | Design for the end user | **N** | Remove from payload. |
| §9 Reversibility | Irreversible checkpoint | **R** | Multi-agent: harness not assumed. Enters the extract compactly with domain examples (DB, prod, external comms). |
| §10 Well-being | Rights, energy, impact | **P** | Principles in canonical doc. Fix MUST-inside-SHOULD. |
| §11 Conflict protocol | `[CONSTITUTIONAL CONFLICT]` block | **R** | Non-native output contract → extract. Fix range → "any constitutional rule". |
| §12 Updating | Immutability, changelog | **D + R-lite** | CODEOWNERS/permissions + line "propose, do not apply". Create changelog or drop the reference. |
| §13.1 Surgical | Touch only what is asked | **Rule exists** | Already in `coding-discipline.md`. Remove from payload; relocate the orphaned line. |
| §13.2 Goal-oriented | Criteria, TDD, verification | **Rule exists** | Already in `coding-discipline.md`. Remove from payload. |
| §13.3 Ambiguity | Local vs escalate tree | **R** | Key piece of the extract. Direction = **pending decision #3**. |
| §13.4 Complexity | Minimal, non-speculative, robustness | **Rule exists + D** | `<simplicity>` + tests/OWASP. Remove from payload. |
| §13.5 Hygiene | Do not mix formatting | **D + N** | Formatter + diff review. Remove. |
| §13.6 Reversible design | Archive/version/PR | **R-lite** | One line in the extract, tied to §9. |
| Closing | Supremacy | — | Condense to one line. |

---

## 5. Decisions already made

| # | Decision | Resolution |
|---|---|---|
| 1 | Loading mechanism | **B — project rule** `always_on` in `.devin/rules/`, derived extract with metadata |
| 2 | "Native" baseline | **Multi-agent**: only base model alignment is assumed; harness behavior is not (§4→P+R, §9→R, §5→D+R) |
| 4 | Role of the Constitution | **Single canonical document**: principles + pointers to rules/mechanics/foundation docs; no additional GEN documents (the extract-rule is a generated derivative, not document expansion) |
| 6 | §9/§10 | Resolved via #2: §9 enters the extract; §10 stays as P principles |
| — | Memory layer | Not assumed adopted; no disposition depends on it |
| — | Foundation docs | Referenced by position with escalation fallback while they remain templates |

---

## 6. ⚠️ PENDING DECISIONS — blocking Phase 3

### #3 — Ambiguity: bounded autonomy or always ask?

Current real conflict: `think-before-acting.md` (`always_on`, strict) contradicts §13.3 (allows local resolution for minor reversible decisions). The strict rule wins de facto because the Constitution is not loaded.

- **Option A — §13.3 tree (recommended).** Objective criteria: touches a planning artifact / affects >1 module / not reversible via `git revert` → escalate; otherwise → resolve locally and declare the assumption at the end. Less friction, verifiable criteria, coherent with §9. Risk: the model misjudges what is "minor".
- **Option B — Always ask.** Maximum safety; more interruptions and is the behavior contributing to the observed "dumbing down".
- **Nuance:** the "state assumptions explicitly" part of `think-before-acting` is kept in both options — the decision is only about when to *ask*.

### #5 — §6.1 (tech stack) and §8.3 (terminology) gates

Both are currently hard gates (ask and wait for approval).

- **Option A — Hard gate.** Fine-grained control; with foundation docs as templates it would escalate constantly during F0; ambiguous boundary ("does a dev-dependency count?").
- **Option B — Flag + proceed.** Flow without interruptions; drift risk (terminology propagated to DB/API is expensive to undo).
- **Option C — Persistence-based hybrid (recommended).** Hard gate only for committed surfaces: §6.1 → manifest dependencies/infra; §8.3 → DB schema, API contracts, UI, docs. Reversible items (convenience tools, internal naming) → flag + proceed.
- **Interaction:** if #3 = tree, option C is almost deduced automatically (a DB field "affects an artifact" → the tree already escalates). **A+C is the coherent package.**

---

## 7. Actionable proposals for Phase 3 (after deciding §6)

1. **Create `.devin/rules/constitution-extract.md`** (`always_on`, ~80–120 lines): `[CONSTITUTIONAL CONFLICT]` block, ambiguity tree (per #3), §9 irreversibles checkpoint, §6.1/§8.3 gates (per #5), secrets line, §5 traceability line, §12 "propose do not apply". Derivation metadata.
2. **Align `think-before-acting.md`** with decision #3 (remove the active contradiction).
3. **Reduce the Constitution to the canonical doc** (~150–200 lines): principles + pointers with "if template → escalate" fallback; §13 → "implemented by `coding-discipline.md`"; precedence "foundation doc > guide example".
4. **Deterministic backlog** (target projects; this repo has no CI): secrets scanner, axe-core/eslint-a11y, CODEOWNERS over the Constitution, formatter, PR template with story link, traceable commits, extract↔constitution drift validation.
5. **Fix integrity defects** (§1.4): §11 range, MUST-inside-SHOULD §10, changelog, §13.1 orphaned line, "I am an AI" §6.2, `MUST — MANDATORY` tautology, complete precedence in `workflow.md`.
6. **Bump to 1.5.0 + create `AGENT_CONSTITUTION_CHANGELOG.md`** on first application.
7. **Document the loading mechanism** in `SGEN_flow.md` and `docs/index.md` — the finding that originated this task.

---

## 8. Estimated impact

- Injectable payload: **~80–120 lines** (vs. 404) → ~70–80% less competition with project rules.
- Canonical doc: ~150–200 lines of principles + pointers.
- "Value alignment" is redistributed: base alignment (N), tooling (D), organization (P). Only what genuinely changes agent behavior remains as a rule: conflict protocol, ambiguity, irreversibles, terminology, tech stack.

---

*Consolidated report — merges the redundancy audit and the enforcement triage. It does not modify the Constitution or any active rules. Phase 3 applies the dispositions once decisions #3 and #5 are resolved.*
