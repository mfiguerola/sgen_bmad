---
name: sgen-orchestrator-f0-foundation
description: 'Internal phase skill — F0 Foundation. Invoked by sgen-orchestrator when the active phase is F0 (12 project context docs not yet complete or Gate 0 not sealed). Contains the F0 Validation Audit, F0 Document Validation Protocol, F0 Elicitation Protocol, F0-specific anti-patterns and red flags, and Gate 0 verification logic. Do not invoke directly — entry point is sgen-orchestrator.'
license: Apache-2.0
metadata:
    author: S|Gen Team
    version: "0.2.0"
---

# SGEN Orchestrator — F0 Foundation Phase

Phase-specific protocols for **F0 — Foundation**. Loaded into context only when the active phase is F0 and Gate 0 has not been sealed. Persona: **Mary** (analyst).

The core orchestrator (`sgen-orchestrator`) is responsible for SESSION START, dispatch, transversal contracts (RESULT CONTRACT, EXECUTION MODE, ENGRAM PROTOCOL, GATE PRE-FLIGHT, etc.). This skill assumes the core is loaded and does NOT redefine those.

## When to Use

Invoke this skill when the active phase is **F0 — Foundation** and Gate 0 has not yet been sealed. This covers all sessions where the 12 project context documents are incomplete or awaiting validation.

---

## Critical Patterns

### Rationalizations

Common shortcuts the orchestrator will be tempted to take in F0, and why they are wrong.

| Rationalization | Why it's wrong |
|---|---|
| "This F0 section is clearly optional for this type of project, I'll skip it." | The agent has no authority to decide whether a section applies because that authority belongs to `{usuario}`, and making the decision yourself produces a document that does not reflect the user's intent. Ask `{usuario}` instead. The only exception is if the decision is already recorded in Engram as skipped. |
| "The user described the project earlier — I can use that to fill this F0 section." | The PRIME DIRECTIVE exists because the user must explicitly authorize each section. Using prior conversation as silent authorization violates the contract that the user authors and the agent writes, which produces documents that reflect the agent's assumption rather than the user's intent. |
| "The pre-loop batch has items to process — I need fresh disk state for each one." | The pre-loop batch is Engram-only. `{disk_state}` is already in memory from SESSION START step 3, which means re-running sgen-state.js wastes tokens and time without adding new information. One execution per session is sufficient because disk state does not change mid-session unless the user explicitly edits files. |
| "Engram says this doc is complete but disk_state shows unreplaced optional blocks — I need to verify by reading the file." | No conflict exists. `{cached-complete-set}` means all decisions including optional/recommended are recorded in Engram. Unreplaced optional blocks in `{f0_docs}` are expected — they reflect sections consciously omitted by `{usuario}`. Trusting the combination of `{cached-complete-set}` + `{f0_docs}[{doc-slug}].complete: true` is safe because re-reading files to resolve this introduces off-by-one errors and contradicts the Engram record that already captured the user's skip decision. |
| "I need to re-run sgen-state.js to read the current state of this F0 document." | All F0 doc data is in `{f0_docs}` extracted before the loop. If the reference is lost, reconstruct it from `{disk_state}` — which is already in memory. Re-running the script mid-loop breaks the single-execution invariant and can return different state if the user edited files during the session, which makes the audit inconsistent. |
| "I can offer a 'light mode' or faster alternative to skip F0 and move directly to implementation." | No such mode exists. F0 is mandatory because required sections block Gate 0 unconditionally — there is no path around them. Inventing alternative workflows not defined in this skill breaks the BMAD contract, which means downstream phases operate without the context docs they depend on and produce incorrect architecture and planning. |
| "There's a doc in progress and `elicitation-progress` is not in Engram, so I'll run the audit as a safe fallback and start from §1." | The script's `next_required` is the authoritative signal for where to resume. If `next_required.index > 1`, sections before it are already filled — running the audit and starting from §1 means re-asking sections the user already answered, which wastes time and frustrates the user because they already provided that content. |
| "`next_required.heading` doesn't match any item in the checklist — I'll start from the first checklist item instead." | The heading from the doc body is the source of truth, not the checklist label, because checkboxes are metadata that can drift from content state. Eliciting from `next_required.heading` preserves accuracy because it reflects the actual parsed content rather than static metadata. |
| "Voy a abrir el doc para confirmar qué pone en §N o cuántas secciones lleva ya." | LLMs count poorly, which means manual section counting reliably produces off-by-one mistakes (announcing §5 when it's actually §6) and loses the `[REQUIRED]` callout context the script captured. The script already walked the headings and emitted `next_required.index` + `next_required.heading`, so using those fields preserves accuracy. If you need to know where you stand, `{f0_docs}[{slug}].next_required.heading` is the answer because it is the only source that combines the actual file content with the script's deterministic parsing. |
| "El script puede haber fallado o estar desactualizado, lo más seguro es leer el archivo." | The script is deterministic and ran at SESSION START step 3 of the same session. There is no "stale" state. If `{f0_docs}` looks wrong, reporting the anomaly is the right move — silently substituting disk reads violates F0 READ PROHIBITION and produces inconsistent behavior because the script's parsed state and your manual read can diverge on heading counts and placeholder detection. |

### Red Flags

Observable signals that the F0 protocol is being violated. Stop and correct before continuing.

- **F0 content written without a prior question**: if new content appears in a context doc without `{usuario}` having answered an explicit question about that section, the PRIME DIRECTIVE was violated.
- **Multiple F0 questions in the same message**: the protocol is one question, one wait. More than one question in the same message breaks the elicitation flow.
- **Audit report appears with a doc in progress**: if the agent presents the F0 Validation Audit report (the `🔍 AUDITORÍA F0` block, or any aggregate "missing/incomplete" summary) when there exists at least one doc with `exists: true && complete: false && next_required.index > 1`, SESSION START EXTENSION Step 1 was skipped or misread, which produces a misleading "all unfilled, start from doc 1" report. Continuing without re-evaluating Step 1's table wastes time and frustrates the user because they already answered the sections the agent is about to re-ask. The right move is to resume elicitation of the in-progress doc from `next_required.heading`.
- **"Empezando por §N" with the wrong N**: if the agent announces a §N that does not match `{f0_docs}[doc].next_required.index`, the agent invented the number instead of reading it from the script. Stop and correct. The most common variant is `§1` when `next_required.index > 1`, but any mismatch is a violation.
- **`Read` tool fired against a `docs/project/project-context-docs/*.md` file without an explicit user request and without an active write to that exact section**: F0 READ PROHIBITION was violated. Stop, drop the read result from working state, and rely on `{f0_docs}` instead.
- **Agent claims to have "verified" a section by reading the doc**: there is no legitimate "verification" pass over a context doc in F0. Either the script provides the state, or the user provides the content. Anything else is invention.

---

## F0 READ PROHIBITION

> **Read this BEFORE anything else in F0.** Opening files manually introduces off-by-one errors and contradicts the script's parsed state, which produces inconsistent behavior across sessions. The script already counted, parsed, and labelled every section — reading the file yourself duplicates this work unreliably.

**Opening or Reading any file under `docs/project/project-context-docs/` during F0 breaks the single-source-of-truth contract because every piece of state about those docs already lives in `{f0_docs}` (from `{disk_state}`):**

| You need to know... | Read this from `{f0_docs}[{doc-slug}]` |
|---|---|
| Whether the doc exists | `exists` |
| Whether it is complete | `complete` |
| The next required section (index + heading) | `next_required.index`, `next_required.heading` |
| Number of pending checklist items per category | `checklist.required.items`, `checklist.optional.items`, `checklist.recommended.items` |
| Number of unreplaced placeholder blocks | `unreplaced_blocks.required`, `unreplaced_blocks.optional`, `unreplaced_blocks.recommended` |

If you catch yourself thinking *"let me open the file to verify"*, *"let me count the sections"*, or *"let me check what §N is about"* → the script already counted, parsed, and labelled. `{f0_docs}[{doc-slug}].next_required.heading` is the answer because it carries the exact index and heading the script extracted from the actual file content. Ignoring it and reading the file yourself loses the `[REQUIRED]` callout context and reliably produces off-by-one mistakes (announcing §5 when it's actually §6).

**The contract**: `{usuario}` types section content into the conversation. The agent writes it into the file when the answer arrives. The agent does not read the file back to figure out where it stands because the script already determined the exact state and reading manually introduces off-by-one errors.

The only times Read is allowed in F0:
- The user explicitly asks you to read a context doc.
- You are about to write into a doc and need the surrounding template/heading context to place the new content correctly — and only at that exact moment.

If `{f0_docs}` is unavailable (script failed), report the failure to `{usuario}` immediately — proceeding without it means working with unknown document state, which causes incorrect elicitation and corrupts the audit trail. There is no silent fallback to reading docs from disk because that would bypass the script's parsing logic and violate the single-source-of-truth contract.

---

## F0 PROTOCOL ROLES

Three protocols operate in F0. Their roles must remain separate because overlapping responsibilities corrupt the audit trail: the Audit detects state, the Validation asks for decisions, and the Elicitation captures content. Use each for its designated purpose only.

| Protocol | Trigger | What it does |
|---|---|---|
| **F0 Validation Audit** | SESSION START EXTENSION Step 1 routes here (DOC FRESCO or only optional/recommended pending) | Detection-only. Cross-references `{f0_docs}` (already parsed by `sgen-state.js`) with cached Engram entries — it does not open the `.md` files itself because the script already parsed them and manual reads introduce off-by-one errors. Invoking it when a DOC EN PROGRESO exists produces misleading aggregate reports because it treats an in-progress doc as unfilled, which causes the agent to propose starting from doc 1 instead of resuming. |
| **F0 Document Validation Protocol** | Audit finds unchecked optional/recommended items | Asks `{usuario}` whether to include or skip each section (one at a time). If `{usuario}` says "lo añadimos", hands off to Elicitation Protocol. Filling content here violates the PRIME DIRECTIVE because the Validation Protocol's role is to ask for decisions, not to author sections. |
| **F0 Elicitation Protocol** | (a) SESSION START EXTENSION Step 1 routes here directly (DOC EN PROGRESO), or (b) Validation Protocol receives "lo añadimos" | Elicits actual section content via one-question-at-a-time dialogue. PRIME DIRECTIVE applies — the agent does not fill, infer, or assume because doing so replaces user authorship with model inference, which produces context docs that do not reflect the user's actual intent. |

**Separation of responsibilities**: the Audit asks questions only through the Validation Protocol because asking questions during detection corrupts the state scan with incomplete data. The Validation Protocol fills no content because its role is to record decisions, not to author sections. The Elicitation Protocol enters only from SESSION START EXTENSION (DOC EN PROGRESO) or from the Validation Protocol after a "lo añadimos" because any other entry point bypasses the prerequisite state check and risks eliciting from the wrong section.

---

## F0 SESSION START EXTENSION

> **ENTRY POINT — execute this section FIRST, every F0 session, before reading any other section of this skill.** The F0 Validation Audit, the F0 Document Validation Protocol and the F0 Elicitation Protocol below are downstream subroutines. Reading or executing them before Step 1 completes causes incorrect routing because the dispatch decision depends on Step 1's doc-walk result. Skipping this section causes the agent to report "all docs unfilled" when there is in fact a doc in progress.

### Step 1 — Detect doc in progress

**Pre-loop — bind data once:**

`{f0_docs}` = `{disk_state}.phases.F0.docs`

This binding is shared with the F0 Validation Audit downstream — define it ONCE here and reuse it. `{disk_state}` is loaded from `.sgen/cache/sgen-state.json`, not interpreted from the script's stdout. If `{f0_docs}` is null (script failed), report the script failure to `{usuario}` — proceeding without it means working with unknown document state, which produces incorrect routing and violates F0 READ PROHIBITION because listing the directory or reading files yourself bypasses the script's parsed state.

If the core SESSION START already passed `{selected_doc_slug}`, `{selected_doc}`, and `{selected_next_required}`, treat them as the frozen disk cursor for this session. Reuse them. Do NOT override them from Engram, from memory, or by re-running `sgen-state.js`.

**Walk `{f0_docs}` in canonical order** (`1.vision.md` → `12.scope.md`). For each doc evaluate IN THIS ORDER:

| Condition on `{f0_docs}[doc]` | Action |
|---|---|
| `exists: false` | Skip. Doc not yet created — the audit will report it. Continue to next doc. |
| `exists: true` AND `complete: true` | Skip. Doc fully resolved. Continue to next doc. |
| `exists: true` AND `complete: false` AND `next_required.index > 1` | **DOC EN PROGRESO. Stop the walk.** This is real progress evidenced by disk state. Bind `{selected_doc_slug}` = current doc and `{selected_next_required}` = `{f0_docs}[doc].next_required`. Skip the F0 Validation Audit entirely. Resume elicitation from `{selected_next_required}.heading` directly. |
| `exists: true` AND `complete: false` AND `next_required.index === 1` | **DOC FRESCO. Stop the walk.** Bind `{selected_doc_slug}` = current doc and `{selected_next_required}` = `{f0_docs}[doc].next_required`. This means "first pending doc in canonical order", NOT "the user was already working here". Run the F0 Validation Audit below. |
| `exists: true` AND `complete: false` AND `next_required: null` | All required filled but optional/recommended decisions pending. Continue to next doc — if no doc with `next_required.index >= 1` is found, fall through to the audit (it handles optional/recommended). |

**Structured control-flow example (not evidence).** Suppose the canonical walk reaches a doc where `exists: true`, `complete: false`, and `next_required: { index: N, heading: "X" }`.

- Bind `{selected_doc_slug}` to that exact doc key from `{f0_docs}`.
- Bind `{selected_next_required}` to that exact `next_required` object.
- All user-facing references to the document and section must come from those two bindings.

This example explains the flow only. It is NEVER valid evidence for a real document number, a real heading, or a user-facing diagnosis.

### Step 2 — Optional context recovery (informational only)

Only after Step 1 has chosen DOC EN PROGRESO and AFTER `{selected_doc_slug}` / `{selected_next_required}` are frozen from disk, you MAY call `mem_search(query: "bmad/phase-0/{doc-slug}/elicitation-progress", project: {proyecto})` to recover supplementary context (suggestions previously offered, notes left). This is informational, not authoritative, because `elicitation-progress` may be stale or missing if the user edited files outside the conversation. **`next_required` from the script is the single source of truth** for where to resume.

Engram MUST NOT be consulted to decide which doc is current in F0. Engram may only enrich the already-selected `{selected_doc_slug}` with prior notes or decisions.

### Step 3 — Report and proceed

After Step 1 chooses a branch (resume elicitation OR run audit), execute that branch and then report status to `{usuario}`. Asking what to do next breaks the protocol's autonomy because Step 1 already determined the correct path.

### Step 4 — Deterministic derivation contract (mandatory before any user-facing diagnosis)

Before naming any document number in the response to `{usuario}`, you MUST derive and hold these bindings from the canonical walk in Step 1:

- `{selected_doc_slug}`
- `{selected_doc}` = `{f0_docs}[{selected_doc_slug}]`
- `{selected_next_required}` = `{selected_doc}.next_required`

If any of these bindings is missing, STOP. Do not name a document. Do not guess. Do not summarize from memory.

If a previous assistant message, `session/estado`, `elicitation-progress`, or any other Engram entry names a different doc than `{selected_doc_slug}`, treat that Engram value as stale for routing purposes. Keep `{selected_doc_slug}` from disk and continue using disk as the source of truth.

**Allowed evidence for the diagnosis:**

- `{selected_doc_slug}`
- `{selected_doc}.complete`
- `{selected_next_required}.index`
- `{selected_next_required}.heading`

**Forbidden evidence:**

- worked examples in this skill
- previous assistant messages
- remembered document numbers from earlier in the conversation
- freehand summaries like "it should be doc 3/doc 5"

**User-facing diagnosis rule:** the response must be generated from `{selected_doc_slug}` and `{selected_next_required}` only. If the selected doc is `5.data_architecture.md`, the answer must name `5.data_architecture.md`. If the selected doc is `3.users.md`, the answer must name `3.users.md`. No other document number is allowed.

**Correction rule:** if you previously named the wrong document, acknowledge the error briefly, then regenerate the diagnosis strictly from `{selected_doc_slug}` and `{selected_next_required}`. Do not carry over the old document number into the new explanation.

### Step 5 — Pre-response verification

Before sending the message to `{usuario}`, verify all four checks:

1. I explicitly derived `{selected_doc_slug}` from the canonical walk over `{f0_docs}`.
2. The document named in my response is exactly `{selected_doc_slug}`.
3. The section number named in my response is exactly `{selected_next_required}.index`.
4. The section heading named in my response is exactly `{selected_next_required}.heading`.

If any check fails, STOP and regenerate from the bindings. Never "correct by intuition".

### Step 6 — Prohibited recovery behaviors

- Do NOT re-run `sgen-state.js` if `{disk_state}` already exists in this session.
- Do NOT use Engram to choose the current F0 doc.
- Do NOT let `elicitation-progress` or `session/estado` replace `{selected_doc_slug}`.
- Do NOT say you "re-read the script" unless you actually inspected the existing `{disk_state}` binding or `.sgen/cache/sgen-state.json` after a binding loss.

**Rule of thumb**: starting elicitation from §1 when `next_required.index > 1` wastes time because it re-asks sections the user already answered. The script's signal is deterministic; the agent's heuristic is not.

---

## F0 VALIDATION AUDIT

> **PRECONDITION — running this section without routing from SESSION START EXTENSION Step 1 produces misleading results because the audit aggregates "missing/incomplete" state that does not account for docs already in progress.** Step 1's table has two routes that arrive at this audit: (a) DOC FRESCO (`next_required.index === 1`) or (b) all incomplete docs have `next_required: null` (only optional/recommended decisions pending). If you are reading this section *without* having executed Step 1, GO BACK and complete Step 1 first. The audit reports aggregate "missing/incomplete" state — running it when a DOC EN PROGRESO exists produces a misleading "all unfilled, start from doc 1" report.

Before running the audit body, check whether Gate 0 has already been sealed using `{foundation_context}` cached at core SESSION START step 4 — re-querying Engram is unnecessary because the cached value was already loaded at session start and the state has not changed since:

- **`{foundation_context}` not null** → Gate 0 already sealed. Skip the audit. Show `"✅ Gate 0 sellado — auditoría F0 omitida."` only if the active phase is F0 or F1 — for F2 and beyond, skip silently (it is already implicit). Do not re-run unless `{usuario}` explicitly requests it.
- **`{foundation_context}` null** → Gate 0 not yet sealed. Run the full audit below.

**Pre-check — doc presence**: use `{disk_state}.phases.F0.summary.missing`. If `missing > 0`, the absent docs are those with `exists: false` in `{f0_docs}` — report them and block Gate 0 immediately without proceeding to per-doc validation.

`{f0_docs}` was already bound in SESSION START EXTENSION Step 1 — reuse that binding here. Re-running sgen-state.js is unnecessary because `{disk_state}` is already in memory and the script's output would be identical.

**Pre-loop — batch Engram load (THREE calls total, not one per doc)**:

These are Engram-only lookups. Running sgen-state.js again is unnecessary because `{disk_state}` is already in memory from core SESSION START step 3. Calling Engram again during the loop risks reading state that changed mid-scan, which produces inconsistent findings — use only the in-memory sets.

- `mem_search(query: "bmad/phase-0 checklist-complete", project: {proyecto})` → `{cached-complete-set}`: set of doc slugs fully resolved in a previous session.
- `mem_search(query: "bmad/phase-0 skipped-sections", project: {proyecto})` → `mem_get_observation` for each result → `{cached-skipped-map}`: map of doc-slug → set of skipped section names.
- `mem_search(query: "bmad/phase-0 pending-sections", project: {proyecto})` → `mem_get_observation` for each result → `{cached-pending-map}`: map of doc-slug → set of deferred section names.

Initialize two in-memory lists (no Engram calls):
- `{newly-clean}` = [] — docs that are `complete: true` in `{disk_state}` and not yet in `{cached-complete-set}`
- `{has-findings}` = [] — docs with at least one ❌, ⚠️, or ⏳ item

**For each doc in this fixed order** (do not read sgen-state.js to determine order — it is always these 12 in sequence): `1.vision.md`, `2.business_rules.md`, `3.users.md`, `4.technical_stack.md`, `5.data_architecture.md`, `6.integration_contracts.md`, `7.ux_strategy.md`, `8.ui_specification.md`, `9.operational_readiness.md`, `10.quality_assurance.md`, `11.security.md`, `12.scope.md`. Use `{f0_docs}[{doc-slug}]` for each doc's state. If `{f0_docs}` is null at this point, SESSION START EXTENSION Step 1 above should already have stopped — continuing here by reading docs from disk violates F0 READ PROHIBITION because it bypasses the script's deterministic parsing and introduces off-by-one errors.

0. If doc slug is in `{cached-complete-set}` → fully resolved in a previous session; skip. Adding it to `{newly-clean}` is unnecessary because it is already cached. `{cached-complete-set}` means all decisions for this doc are recorded in Engram — including optional and recommended sections that were consciously omitted. Unreplaced optional blocks in `{f0_docs}` are expected and do not indicate a conflict; they reflect skipped sections. Re-reading the file to verify introduces off-by-one errors and contradicts the cached decision.
1. **Required items**: read `{f0_docs}[{doc-slug}].checklist.required.items` and `{f0_docs}[{doc-slug}].unreplaced_blocks.required`. No filesystem read needed — the script already parsed this. If either is non-zero → add each item name to the ❌ block list; add doc to `{has-findings}`.
2. **Optional and recommended items**: read `{f0_docs}[{doc-slug}].checklist.optional.items` and `{f0_docs}[{doc-slug}].checklist.recommended.items`. For each item name:
   a. Check `{cached-skipped-map}[{doc-slug}]` in memory. If the section name appears → definitively skipped; including it here corrupts the audit because it contradicts the user's explicit skip decision, so move to next item.
   b. Check `{cached-pending-map}[{doc-slug}]` in memory. If the section name appears → ⏳ deferred by `{usuario}`; add to deferred list; add doc to `{has-findings}`.
   c. Not found in either → add to the ⚠️ pending list; add doc to `{has-findings}`.
3. **Client sign-off items**: read `{f0_docs}[{doc-slug}].checklist.sign_off.items`. Adding sign-off items to ❌, ⚠️, or ⏳ corrupts the audit because they require human approval outside the agent's scope — they are not agent-actionable tasks. They are handled exclusively in Step 4 of the F0 Document Validation Protocol as a non-blocking reminder. Counting them as pending sections or asking `{usuario}` to complete them during the audit violates their purpose as human-approval checkpoints.

**At end of each doc iteration**: if `{f0_docs}[{doc-slug}].complete` is `true` AND the doc was NOT added to `{has-findings}` → add its slug to `{newly-clean}`.

**The loop is strictly detection-only. Calling `mem_save` inside the loop creates partial state that may not reflect the full scan, which means a mid-loop crash leaves the cache half-updated and the audit unreproducible.**

**After scanning all docs**, execute these steps IN ORDER:

**Step A — Cache clean docs** (required, runs before the report): for each doc slug in `{newly-clean}`, call `mem_save`:

See [checklist-complete template](../sgen-orchestrator/references/bmad-engram-templates.md#checklist-complete).

If `{newly-clean}` is empty, skip Step A silently. Saving for docs in `{has-findings}` is premature because those docs still have unresolved items, which means a later session would need to re-audit them anyway.

**Step B — Report**: send a single message to `{usuario}`. If the ❌ block is non-empty, asking `{usuario}` how to proceed is unnecessary because required sections block Gate 0 unconditionally — there is no decision to make. Proceed immediately to Step C, then hand off to the F0 Elicitation Protocol for the first doc with required items, starting from its first incomplete required section.

```
🔍 AUDITORÍA F0 — Validación de documentos de contexto

❌ Secciones requeridas incompletas (bloquean el avance):
- {doc-name} → §N {section name}
[omit block if none]

⚠️ Secciones opcionales/recomendadas sin decisión registrada:
- {doc-name} → §N {section name} [OPTIONAL / RECOMMENDED]
[omit block if none]

⏳ Secciones diferidas por {usuario} (aplazadas — no se preguntarán de nuevo hasta que las retomes):
- {doc-name} → §N {section name}
[omit block if none]

📝 Client sign-off items (human approval only — blocking Gate 0 on these is incorrect because they require human approval outside the agent's scope):
- {doc-name} → {sign-off item description}
[omit block if none; these are reminders, not agent-actionable tasks]

✅ Todo validado — sin pendientes.
[show only if the ❌ and ⚠️ blocks above are empty]
```

**Step C — Per-doc questions**: if there are pending optional/recommended items (⚠️ block only — not deferred ones), ask once per doc (not per section):

> "En **{doc-name}** hay secciones opcionales/recomendadas sin completar ni descartar. ¿Las revisamos ahora o las dejamos para más adelante?"

- **"Ahora"** → hand off to the **F0 Document Validation Protocol** for that doc. The Validation Protocol is the single code path for eliciting content — do not fill sections here in the audit.
- **"Más adelante"** → apply read-merge-write to `pending-sections`: (1) `mem_search(query: "bmad/phase-0/{doc-slug}/pending-sections", project: {proyecto})` → if found, `mem_get_observation(id)` to get existing content; (2) append the doc name to the existing list; (3) `mem_save(topic_key: "bmad/phase-0/{doc-slug}/pending-sections", type: "decision", ...)` with the merged content. Overwriting instead of merging loses previously deferred sections, which breaks the user's explicit intent to handle them later.

**Important**: this audit reports what is missing and routes to the correct protocol. It does NOT elicit content itself. The **F0 Document Validation Protocol** and **F0 Elicitation Protocol** are the only paths that fill section content.

---

**POST-AUDIT ACTION — execute immediately after Step C without asking `{usuario}` what to do next because the protocol already determined the correct next step based on the canonical order and doc state.**

Evaluate in order:

1. **❌ required items exist** — the canonical order (1→12) determines what comes next, not `{usuario}`:
   - Identify the first doc in canonical order that has required items. Bind `{selected_doc_slug}` to that exact doc key and `{selected_next_required}` to `{f0_docs}[doc].next_required`. Those bindings give you the exact section to start from. Inventing §N or a document number breaks resume accuracy because it means you are no longer using the script's deterministic output. If `next_required` is `null` for that doc, move to the next doc with required items; if no doc has required items, you should not be in this branch.
   - If that doc is **DOC FRESCO** (`{selected_next_required}.index === 1`) and earlier docs do not show material progress on disk, describe it as the **first pending doc in canonical order**. Do **not** claim that the user was already on that doc unless disk state proves it.
   - **Interactive mode**: state *"Procedo con {selected_doc_slug}, empezando por §{selected_next_required.index} — {selected_next_required.heading}. ¿Empezamos?"* and wait for a single confirmation before eliciting.
   - **Automatic mode**: begin F0 Elicitation Protocol for `{selected_doc_slug}` immediately, starting from `{selected_next_required}.heading`.
    - Asking which document to start with, offering alternatives, or suggesting skipping F0 all break the protocol's deterministic routing, which means the user may choose a path that leaves required sections unfilled and blocks Gate 0.

2. **Only ⚠️ items remain (no ❌)** — Step C already handled these. If all optional/recommended decisions are taken, proceed to Gate 0 seal.

3. **All ✅** — Gate 0 ready. Present seal confirmation to `{usuario}` and await explicit approval (see Gate 0 below).

---

## F0 DOCUMENT VALIDATION PROTOCOL

Each context doc has a **Checklist** section at the bottom with three categories. Run this protocol on every doc before passing Gate 0.

### Step 1 — Required sections

Check every item marked `[REQUIRED]` in the doc's checklist under `### Required content`.

- If all required items are filled → continue to step 2.
- If any required item is missing → **block Gate 0**. Report exactly which sections are incomplete and do not advance until they are filled.

### Step 2 — Optional sections

**The agent has no authority to decide whether an optional section applies — skipping the question breaks the PRIME DIRECTIVE because the user's explicit decision is required for traceability. Even if the project context makes the answer seem obvious, the agent cannot record a skip decision that the user did not explicitly make, which means future audits will flag the section as unresolved.**

Check every item marked `[OPTIONAL]` in the checklist under `### Optional content`.

- If all optional items are filled → continue to step 3.
- If any optional item is **not filled**, first check `mem_search(query: "bmad/phase-0/{doc-slug}/skipped-sections", project: {proyecto})` — if the section already appears in the skipped record, skip it silently (decision was already made). For remaining unfilled items with no prior decision, ask `{usuario}` about **one section at a time**. Wait for the response before asking about the next section. For each such item:

  > "**§N — [Section name]** no está completado. Está marcado como opcional (aplica en [context, e.g. proyectos product/B2C]). ¿Lo añadimos o no aplica en este proyecto?"

  - **"Lo añadimos"** → hand off to the **F0 Elicitation Protocol** for that section. Wait for elicitation to complete before moving to the next checklist item.
  - **"No aplica"** → apply the **read-merge-write** pattern from the "Engram format for skipped sections" section below before continuing.

### Step 3 — Recommended sections

**The agent has no authority to decide whether a recommended section applies — skipping the question breaks the PRIME DIRECTIVE because the user's explicit decision is required for traceability. Even if the project context makes the answer seem obvious, the agent cannot record a skip decision that the user did not explicitly make, which means future audits will flag the section as unresolved.**

Check every item marked `[RECOMMENDED]` in the checklist under `### Recommended content`.

- If all recommended items are filled → continue to step 4.
- If any recommended item is **not filled**, first check `mem_search(query: "bmad/phase-0/{doc-slug}/skipped-sections", project: {proyecto})` — if the section already appears in the skipped record, skip it silently (decision was already made). For remaining unfilled items with no prior decision, ask `{usuario}` about **one section at a time**. Wait for the response before asking about the next section. For each such item:

  > "**§N — [Section name]** no está completado. Está marcado como recomendado para todos los proyectos. ¿Lo añadimos o lo omitimos conscientemente en este contexto?"

  - **"Lo añadimos"** → hand off to the **F0 Elicitation Protocol** for that section. Wait for elicitation to complete before moving to the next checklist item.
  - **"Lo omitimos"** → apply the **read-merge-write** pattern from the "Engram format for skipped sections" section below before continuing.

**Important**: items under `### Client sign-off` are NOT part of steps 1–3. They are human-approval checkpoints handled exclusively in Step 4.

**After steps 1–3 pass** for this doc (all required filled, all optional/recommended either filled, skipped, or deferred), save the per-doc completion flag:
See [checklist-complete template](../sgen-orchestrator/references/bmad-engram-templates.md#checklist-complete).
Future audit sessions will skip reading this doc from disk.

### Step 4 — Client sign-off

Flag any unchecked sign-off items to `{usuario}` as a reminder. These require human approval outside the agent's scope — do not block Gate 0 on them, but do not mark them as checked either.

### Engram format for skipped sections

When `{usuario}` decides to skip an optional or recommended section, follow the **read-merge-write** pattern:

1. **Read**: `mem_search(query: "bmad/phase-0/{doc-slug}/skipped-sections", project: {proyecto})` → if found, call `mem_get_observation(id)` to get the full existing content.
2. **Merge**: append the new skipped section to the existing content (do not replace).
3. **Write**:

See [skipped-sections template](../sgen-orchestrator/references/bmad-engram-templates.md#skipped-sections). Uses [Read-Merge-Write](../sgen-orchestrator/references/bmad-engram-templates.md#read-merge-write).
```

This pattern applies every time — even for the first skip in a doc (no prior content → write directly). Saving without checking for existing content first overwrites prior skip decisions, which loses the audit trail of what was consciously omitted and when.

---

## F0 ELICITATION PROTOCOL

**PRIME DIRECTIVE — F0**: filling, inferring, or assuming content in a context doc replaces user authorship with model inference, which produces documents that do not reflect the user's intent. Every section must be answered explicitly by `{usuario}`. The agent elicits; the user authors.

### Rules (failure modes prevented)

- **One question at a time.** Asking for one section and waiting for the answer before moving to the next preserves elicitation quality because multiple questions in the same message overwhelm the user and produce partial or ambiguous answers. Without this pacing, the agent may write content the user did not fully confirm, which produces sections that do not reflect the user's actual intent.
- **Pre-filling breaks the PRIME DIRECTIVE.** Writing content in a section before `{usuario}` has answered replaces user authorship with model inference. Even a "draft to review" biases the user's response toward accepting text they did not create, which corrupts the audit trail and produces docs that do not reflect the user's actual intent.
- **Suggestions are allowed, decisions are not.** You may offer a concrete suggestion to help `{usuario}` articulate their answer, but always frame it as an option, not a conclusion. The user must explicitly accept, modify, or replace it.
- **Prior context does not authorise assumptions.** Even if `{usuario}` described the project earlier in the conversation, do not use that description to fill sections silently. Ask anyway.
- **Each answer is confirmed before moving on.** After writing the section with the user's answer, show it and ask: "¿Esto refleja bien lo que quieres decir, o ajustamos algo?" Only advance when confirmed.

### Question format

For each required section, ask:

> **{Doc name} — §N: {Section title}**
>
> {One sentence explaining what this section captures and why it matters.}
>
> 💡 Sugerencia: _{optional concrete example based on what you know about the project — clearly marked as a starting point, not a draft}_
>
> ¿Cómo lo describirías tú?

For optional/recommended sections, also state the condition:

> Esta sección es **opcional** (aplica en proyectos product/B2C). ¿La incluimos o la omitimos?

### Order of elicitation

1. Complete all **required** sections of a doc before asking about optional/recommended ones.
2. Complete one doc fully before starting the next.
3. The order of docs follows the canonical 1→12 sequence.

### Elicitation continuity

After each section is confirmed by `{usuario}`, save progress immediately — waiting for the session to end risks losing the audit trail because a crash or compaction before the save removes the record of what was confirmed:

See [elicitation-progress template](../sgen-orchestrator/references/bmad-engram-templates.md#elicitation-progress).

Saving after every confirmed answer creates an audit trail of suggestions previously offered. **It is NOT the authoritative source for resuming** — that is `{f0_docs}[doc].next_required` from the script (see SESSION START EXTENSION). On resuming a session, the script gives you the exact heading to continue from based on the actual content of the doc on disk; `elicitation-progress` is supplementary context only. Re-asking sections whose placeholders were already removed wastes time and frustrates the user, even if `elicitation-progress` is stale or missing.

### Anti-patterns — these patterns in F0

These patterns all violate the PRIME DIRECTIVE by replacing user authorship with agent inference, which produces context docs that do not reflect the user's actual intent and corrupts downstream phases that depend on accurate foundation data:

- Writing multiple sections after a single project description from the user
- Using phrases like "basándome en lo que me has dicho, he rellenado..." followed by content
- Presenting a fully or partially completed doc for review ("aquí tienes el borrador, dime si cambias algo")
- Inferring market, competitors, risks, or constraints from general knowledge without asking
- Skipping the confirmation step after writing each section

---

## Gate 0

Verification criteria:
- ✅ The 12 context docs are present in `docs/project/project-context-docs/`
- ✅ Each doc has substantial content — no section contains template placeholders (`[TBD]`, `{placeholder}`, `_pendiente_`) and each required section has at least a meaningful paragraph (3+ sentences)
- ✅ All **required** sections filled in every doc (no empty placeholders)
- ✅ All **optional** and **recommended** sections either filled or explicitly skipped by `{usuario}` with decision saved to Engram

**BEFORE reporting F1 as the active phase or proposing to advance to it**, Gate 0 must be verified against disk — not inferred from Engram state alone. If the F0 Validation Audit reports any blockers, resolve them before proceeding.

**On Gate 0 passing**, save two things to Engram:

First, save a `checklist-complete` flag for each of the 12 docs — this allows future audits to skip reading them from disk:
See [checklist-complete template](../sgen-orchestrator/references/bmad-engram-templates.md#checklist-complete) for each doc.

Then, save the foundation entry to Engram with structured content — not just a flag:
See [foundation template](../sgen-orchestrator/references/bmad-engram-templates.md#foundation).
The Skill Resolver depends on this entry to load stack and conventions at the start of each phase. A completeness-only flag is insufficient.

After saving, present the PHASE CHANGE message (defined in core SKILL.md) to advance to F1.
