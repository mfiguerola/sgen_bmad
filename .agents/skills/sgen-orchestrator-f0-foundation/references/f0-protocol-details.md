# F0 Protocol Details

## Protocol Roles

| Protocol | Trigger | Role |
|---|---|---|
| **F0 Validation Audit** | SESSION START EXTENSION chooses **DOC FRESCO** or **optional/recommended only** | Detect state only. Cross-reference `{f0_docs}` with cached Engram records. Do not read `.md` docs manually. |
| **F0 Document Validation Protocol** | Audit finds unresolved optional/recommended items | Ask `{usuario}` for include/skip decisions one section at a time. Do not author content here. |
| **F0 Elicitation Protocol** | SESSION START EXTENSION chooses **DOC EN PROGRESO**, or Validation receives "lo añadimos" | Capture actual section content one question at a time. PRIME DIRECTIVE applies. |

## Canonical F0 Doc Order

1. `1.vision.md`
2. `2.business_rules.md`
3. `3.users.md`
4. `4.technical_stack.md`
5. `5.data_architecture.md`
6. `6.integration_contracts.md`
7. `7.ux_strategy.md`
8. `8.ui_specification.md`
9. `9.operational_readiness.md`
10. `10.quality_assurance.md`
11. `11.security.md`
12. `12.scope.md`

## Session Start Extension — Detailed Flow

### Step 1 — Detect doc in progress

Bind `{f0_docs}` = `{disk_state}.phases.F0.docs` once. If core already passed `{selected_doc_slug}`, `{selected_doc}`, and `{selected_next_required}`, reuse them as the frozen disk cursor.

Walk `{f0_docs}` in canonical order and stop at the first matching condition:

| Condition | Branch |
|---|---|
| `exists: false` | Skip; audit will report missing doc. |
| `exists: true && complete: true` | Skip; doc already resolved. |
| `exists: true && complete: false && next_required.index > 1` | **DOC EN PROGRESO**. Bind `{selected_doc_slug}` and `{selected_next_required}`. Skip audit. Resume elicitation directly from `next_required.heading`. |
| `exists: true && complete: false && next_required.index === 1` | **DOC FRESCO**. Bind `{selected_doc_slug}` and `{selected_next_required}`. Run the F0 Validation Audit. |
| `exists: true && complete: false && next_required: null` | Required sections are filled; keep walking. If no doc with `next_required.index >= 1` appears, fall through to the audit for optional/recommended handling. |

### Step 2 — Optional context recovery

Only after Step 1 chose **DOC EN PROGRESO**, you may read `bmad/phase-0/{doc-slug}/elicitation-progress` from Engram as supplementary context. Never use it to choose the current doc or section.

### Step 3 — Report and proceed

Execute the routed branch immediately. Do not ask `{usuario}` what to do next.

### Step 4 — Deterministic derivation contract

Before any user-facing diagnosis, derive and hold:

- `{selected_doc_slug}`
- `{selected_doc}` = `{f0_docs}[{selected_doc_slug}]`
- `{selected_next_required}` = `{selected_doc}.next_required`

Allowed evidence: `{selected_doc_slug}`, `{selected_doc}.complete`, `{selected_next_required}.index`, `{selected_next_required}.heading`.

Forbidden evidence: worked examples, prior assistant messages, remembered doc numbers, freehand guesses, Engram values that disagree with disk routing.

### Step 5 — Pre-response verification

Verify all four checks before replying:

1. `{selected_doc_slug}` came from the canonical walk.
2. The named doc equals `{selected_doc_slug}`.
3. The named section number equals `{selected_next_required}.index`.
4. The named heading equals `{selected_next_required}.heading`.

If any check fails, regenerate from bindings only.

### Step 6 — Prohibited recovery behaviors

- Do not re-run `sgen-state.js` if `{disk_state}` already exists in-session.
- Do not use Engram to choose the current F0 doc.
- Do not let `elicitation-progress` or `session/estado` replace `{selected_doc_slug}`.
- Do not claim you "re-read the script" unless you actually inspected the existing `{disk_state}` binding or `.sgen/cache/sgen-state.json` after binding loss.

Rule of thumb: if `next_required.index > 1`, starting from §1 is wrong.

## F0 Validation Audit — Detailed Flow

### Preconditions

- Run this only after SESSION START EXTENSION routing.
- If `{foundation_context}` is not null, Gate 0 is already sealed. Skip the audit; show `✅ Gate 0 sellado — auditoría F0 omitida.` only if the active phase is F0 or F1.
- Use `{disk_state}.phases.F0.summary.missing` to detect absent docs and block Gate 0 immediately when `missing > 0`.

### Batch Engram load

Use only these cached lookups before the loop:

- `bmad/phase-0 checklist-complete` → `{cached-complete-set}`
- `bmad/phase-0 skipped-sections` → `{cached-skipped-map}`
- `bmad/phase-0 pending-sections` → `{cached-pending-map}`

Do not call Engram or re-run the state script inside the per-doc loop.

### Detection loop

For each canonical doc:

0. If the slug is already in `{cached-complete-set}`, skip it.
1. Read required items from `{f0_docs}[slug].checklist.required.items` and `unreplaced_blocks.required`. Add each missing required item to the ❌ findings.
2. Read optional and recommended items from `{f0_docs}[slug].checklist.optional.items` and `.recommended.items`.
   - If item exists in `{cached-skipped-map}[slug]`, skip it silently.
   - If item exists in `{cached-pending-map}[slug]`, mark it ⏳ deferred.
   - Otherwise mark it ⚠️ pending decision.
3. Read client sign-off items from `{f0_docs}[slug].checklist.sign_off.items` only as reminders. Never turn them into ❌/⚠️/⏳ actionable findings.
4. If `{f0_docs}[slug].complete === true` and the doc has no findings, add it to `{newly-clean}`.

### After the loop

1. Cache every slug in `{newly-clean}` with the checklist-complete template.
2. Send the audit report with the exact blocks `❌`, `⚠️`, `⏳`, `📝`, and `✅` as applicable.
3. For each doc with only ⚠️ unresolved optional/recommended items, ask once per doc: `En **{doc-name}** hay secciones opcionales/recomendadas sin completar ni descartar. ¿Las revisamos ahora o las dejamos para más adelante?`
4. If `{usuario}` says `Más adelante`, apply read-merge-write to `bmad/phase-0/{doc-slug}/pending-sections`.
5. Do not elicit content inside the audit. Route into Validation or Elicitation instead.

### Post-audit action

Evaluate immediately after Step 3 above:

1. If ❌ required items exist, choose the first doc in canonical order with required findings, derive `{selected_doc_slug}` and `{selected_next_required}`, and continue from there.
   - Interactive mode: `Procedo con {selected_doc_slug}, empezando por §{selected_next_required.index} — {selected_next_required.heading}. ¿Empezamos?`
   - Automatic mode: begin elicitation immediately from `{selected_next_required}.heading`.
2. If only ⚠️ items remain, continue with Validation decisions and then seal Gate 0 when all decisions are resolved.
3. If all findings are ✅, Gate 0 is ready.

Never ask which document to start with.

## Validation + Elicitation Details

### Validation protocol

1. Check all `[REQUIRED]` items first. Missing required items block Gate 0.
2. For each unresolved `[OPTIONAL]` item not already skipped, ask exactly:

   `**§N — [Section name]** no está completado. Está marcado como opcional (aplica en [context]). ¿Lo añadimos o no aplica en este proyecto?`

3. For each unresolved `[RECOMMENDED]` item not already skipped, ask exactly:

   `**§N — [Section name]** no está completado. Está marcado como recomendado para todos los proyectos. ¿Lo añadimos o lo omitimos conscientemente en este contexto?`

4. On `Lo añadimos`, hand off to the Elicitation Protocol.
5. On `No aplica` or `Lo omitimos`, apply read-merge-write to `bmad/phase-0/{doc-slug}/skipped-sections`.
6. After required/optional/recommended checks pass for a doc, save its checklist-complete flag.
7. Treat `Client sign-off` only as reminder items; do not block Gate 0 on them.

### Elicitation protocol

Prime directive: the agent elicits; `{usuario}` authors.

Rules:

- Ask one question at a time.
- Never pre-fill or infer section content.
- Suggestions are allowed only as optional starting points.
- Prior conversation never authorizes silent assumptions.
- After writing each answer, confirm: `¿Esto refleja bien lo que quieres decir, o ajustamos algo?`

Question format:

```text
{Doc name} — §N: {Section title}

{One sentence explaining what the section captures and why it matters.}

💡 Sugerencia: {optional example, clearly framed as an option}

¿Cómo lo describirías tú?
```

For optional/recommended sections, also state whether the section is optional and ask whether to include or omit it.

Order:

1. Finish required sections before optional/recommended ones.
2. Finish one doc before moving to the next.
3. Follow canonical doc order 1→12.

After each confirmed answer, save `elicitation-progress` immediately. It is supplementary context only; `next_required` on disk remains the authoritative resume cursor.
