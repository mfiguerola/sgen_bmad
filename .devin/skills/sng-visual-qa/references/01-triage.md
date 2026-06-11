# Phase 1 — Triage & Scope Definition

**You are executing Phase 1 of the sng-visual-qa skill.**

Phase 0 is complete. Both images are verified on disk. Your sole objective in this phase is to produce a **Scope Manifest** — a structured document that Phase 2 will use to execute a focused, high-quality analysis.

**Do not produce findings. Do not inspect CSS properties. Do not write analysis to the chat.**
Your only output is the Scope Manifest and the human gate that follows it.

> **PARITY mode terminology**: if `comparison_mode = URL_VS_URL`, replace "Figma" with "Referencia" and "browser" with "Nuevo" in all manifest fields, gate messages, and user-facing outputs produced in this phase. The analysis logic is identical — only the labels differ. The left image (`figma-current.png`) is the reference/original; the right image (`browser-current.png`) is the new/target implementation.

---

## Reference files

Before starting, confirm you have access to:
- `skills/sng-visual-qa/references/CAUSE-TAXONOMY.md`
- `skills/sng-visual-qa/references/NOISE-FILTERS.md`

---

## Execution sequence

Execute all steps in order. Do not skip any.

---

### T1 — Holistic read

Look at both images simultaneously as a designer on first glance. Do not zoom into details.

Answer internally:
1. Are both images showing the same view and functional purpose?
2. Is there an obvious structural break (collapsed layout, major zone missing, completely wrong component)?
3. What is the overall fidelity level? High / Medium / Low / Broken

**If the views do NOT correspond** → set `GO/HOLD/INVALID: INVALID — [what left image shows] vs [what right image shows]` and produce the manifest immediately. Do not execute T2–T6. (In PARITY mode: "left image" = Referencia, "right image" = Nuevo.)

---

### T2 — Context validation

**Scale check:**
- Were both captures taken at the same effective scale?
- Are there signs of double-scaling (one image unusually sharp or blurry relative to the other)?
- Emit: `scale_match: PASS | UNCERTAIN | FAIL`

**Data state check:**
- Count visible data items in comparable areas (table rows, list items, card count)
- If counts differ significantly → `data_state: MISMATCH — [what differs]`
- If counts appear equal → `data_state: MATCH`
- If no countable data → `data_state: UNKNOWN`

**Validity verdict:**
- PASS + MATCH/UNKNOWN → `validity: PROCEED`
- UNCERTAIN or MISMATCH → `validity: CAUTION — [specific note]`
- scale_match FAIL → `validity: HOLD — scale mismatch, re-capture recommended`

A HOLD verdict ends Phase 1. Do not proceed to Phase 2. Report the blocking condition to the user.

---

### T3 — Dynamic zone detection

**Do not use a hardcoded zone list.** Infer zones from what is actually visible in the Figma image.

**Step 0 — wrapper container scan (before listing individual zones):**
Look for large containers (> 30% of the frame area) that visually group multiple sections together and appear to have a distinct background tint — even a very subtle gray or off-white. If found, register it as a zone before the inner sections (e.g. `brand-config-container`, `content-wrapper`). These are often the hardest to spot because the tint is nearly white. Mark such zones with a note: `[possible structural bg — verify in analysis]`.

For each visually distinct UI region:
1. Assign a name using standard UI vocabulary (below)
2. Note its position (top / bottom / left / center / right)
3. Estimate its visual area as a % of total frame
4. **Note the perceived background color of the zone** — even if it appears white, write `bg: white-apparent` or `bg: off-white/gray-tinted` or `bg: clearly colored`. Mandatory for container, panel, card, wrapper, content-area, and sidebar zones. This is not a finding — it is contextual metadata for T4 and T5.

Standard names (use only those present):
`page-header` · `top-nav` · `breadcrumb` · `page-title-bar` · `action-bar` · `sidebar` · `filter-panel` · `content-area` · `card-grid` · `list` · `detail-panel` · `form` · `modal` · `footer` · `status-bar` · `data-table` · `hero` · `toolbar`

If no standard name fits, invent a descriptive one (e.g. `metric-cards-row`, `user-profile-strip`).

If the user specified zones to exclude, identify which detected zones they map to and mark them `EXCLUDED — [user reason]`.

**FOCUS mode — apply after exclusions:**

If `FOCUSED_ZONES` is non-empty (set during flag parsing in Phase 0):
1. For each detected zone that does **not** match any entry in `FOCUSED_ZONES` → mark as `EXCLUDED — out of focus scope` (unless already marked EXCLUDED for another reason)
2. Use fuzzy matching to map user's natural language to detected zone names: *"header"* matches `page-header` or `top-nav`; *"sidebar"* matches `sidebar` or `filter-panel`; *"form"* matches `form` or `detail-panel`. Use judgment — the goal is to honour the user's intent.
3. If a zone is in `FOCUSED_ZONES` AND in the user's EXCLUDED_ZONES list → `EXCLUDED` wins. Mark as `EXCLUDED — explicitly excluded by user (overrides focus)`.
4. If a FOCUSED_ZONES entry does not match any detected zone → add a warning in TRIAGE NOTES: *"FOCUS zone '[name]' not detected in images — verify the zone is visible in the captured view."*

The net result: only zones matching `FOCUSED_ZONES` entries remain active. All others are EXCLUDED and skipped in Phase 2.

---

### T4 — Per-zone divergence estimation

For each zone from T3, do a rapid visual pass on both images:

- **HIGH** — visible difference that a designer would immediately notice
- **LOW** — minor differences visible on close inspection; overall structure matches
- **NONE** — zone appears identical or nearly identical

Also note: is the zone **missing entirely** from the browser? → `divergence: HIGH (MISSING)`

**Near-white background override**: if the T3 annotation for a zone reads `bg: off-white/gray-tinted` or `bg: white-apparent` AND the zone is a structural container (panel, card, wrapper, content-area, sidebar), do **not** assign `NONE` solely because the backgrounds look the same to you. Assign `LOW` instead, and add note `[bg-check-required]`. Near-white and near-gray backgrounds (#D8–#F5) are perceptually indistinguishable at screenshot resolution — the only way to confirm NONE is to run A2.1.5. A zone with `[bg-check-required]` is always sent to Phase 2.

Assign a priority number to HIGH and LOW zones (1 = most divergent / most prominent). NONE zones get no priority — they are skipped in Phase 2.

---

### T5 — Aspect activation

Based on observed divergence, decide which aspects Phase 2 should analyze. Be conservative: only activate an aspect if you can see evidence of a difference in at least one zone.

| Aspect | Activate if... |
|---|---|
| `layout` | Structural differences, missing elements, position changes |
| `sizing` | Elements appear proportionally different (~15%+) |
| `spacing` | Gaps or padding appear visually tighter or looser |
| `typography` | Text weight, size hierarchy, or family appears different |
| `color` | **Always activate** if any zone in scope is a container, panel, card, wrapper, content-area, or sidebar — regardless of whether a color difference is visible. Structural container backgrounds in the #D8–#F5 range are perceptually indistinguishable at screenshot resolution; the check must be unconditional for these zones. Also activate for any visible non-background color difference beyond NOISE-FILTERS #3 threshold. Exception: FAST mode override below. **Note:** A2.1.5 (Mandatory Surface Scan in Phase 2) is orthogonal to this activation — it verifies structural container backgrounds unconditionally, even when `color` is ✗ here. This activation controls element-level color sampling in A2.2 only. |
| `effects` | Shadows, border-radius, or glows appear different or absent |
| `icons` | Icon identity, size, or appearance differs |
| `states` | Active/selected/disabled state shown differs |

**If `validity: CAUTION` due to data mismatch** → mark `layout` and `sizing` as `⚠ active (data-dependent)`. Phase 2 must annotate findings in these aspects with data dependency.

**If you cannot see any evidence of a difference in an aspect across all zones** → mark it ✗.

**FAST mode override:** If `FAST_MODE: true`, force `color` to `✗ color  (FAST mode — visual notes only, no sampling)` regardless of what visual inspection suggests. Do not activate the `color` aspect. Phase 2 will handle visible color impressions via its FAST mode branch.

---

### T6 — Special flags

Check and flag any that apply:

- `squircle_corners` — design shows corners smoother than standard CSS `border-radius`
- `data_content_differs` — text or count differences exist beyond structure
- `colored_shadows` — design uses non-black, non-gray shadows
- `dense_icon_area` — zones with many icons < 24px where confidence will be low
- `custom_font_weight` — design uses variable weights (e.g. 350, 450) without standard CSS mapping

---

### T7 — Produce Scope Manifest

Output the Scope Manifest using this exact format. Fill every field. Do not omit sections.

```
SCOPE MANIFEST — sng-visual-qa
──────────────────────────────────

VIEW: [VIEW_NAME]
DATE: [YYYY-MM-DD]
MODE: FIGMA_VS_BROWSER | URL_VS_URL
FOCUS: [zone-name, zone-name] | NONE
REFERENCIA: [W]×[H]px    (label: "Figma" in FIGMA_VS_BROWSER, "Referencia" in URL_VS_URL)
NUEVO:      [W]×[H]px    (label: "Browser" in FIGMA_VS_BROWSER, "Nuevo" in URL_VS_URL)

CONTEXT
  scale_match:  PASS | UNCERTAIN | FAIL
  data_state:   MATCH | MISMATCH — [note] | UNKNOWN
  validity:     PROCEED | CAUTION — [note] | HOLD — [note]
  fast_mode:    true | false

ZONES
  [zone-name]    divergence: HIGH    priority: N     bg: [perceived]    [MISSING if absent in target]
  [zone-name]    divergence: LOW     priority: N+1   bg: [perceived]    [bg-check-required if structural container]
  [zone-name]    divergence: NONE    SKIP            bg: [perceived]
  [zone-name]    EXCLUDED — [reason: user-specified | out of focus scope | explicitly excluded by user (overrides focus)]

ACTIVE ASPECTS
  ✓ layout        [brief reason]
  ✓ typography    [brief reason]
  ✗ spacing       appears identical — skip
  ⚠ sizing        active — data-dependent findings expected
  ...

SPECIAL FLAGS
  [ ] squircle_corners
  [ ] data_content_differs
  [ ] colored_shadows
  [ ] dense_icon_area
  [ ] custom_font_weight

TRIAGE NOTES
  [2–3 sentences: holistic impression, most critical divergence, overall fidelity level]
  [If FOCUS mode: note which zones are in scope and which were excluded by focus]
  [If URL_VS_URL: note that this is a parity comparison — differences represent regressions]

GO / HOLD / INVALID: [verdict]

GATE: AUTO-PROCEED | CONFIRM-REQUIRED — [reason]
```

**Resolve `GATE` using these rules — evaluate in order, first match wins:**

| Condition | GATE |
|---|---|
| `GO/HOLD/INVALID` is `HOLD` | `CONFIRM-REQUIRED — [hold reason]` |
| `GO/HOLD/INVALID` is `INVALID` | `CONFIRM-REQUIRED — views do not match` |
| `validity: HOLD` | `CONFIRM-REQUIRED — [hold reason]` |
| `scale_match: FAIL` | `CONFIRM-REQUIRED — scale mismatch detected` |
| `scale_match: UNCERTAIN` | `CONFIRM-REQUIRED — scale uncertain, findings may be unreliable` |
| `data_state: MISMATCH` | `CONFIRM-REQUIRED — data mismatch may inflate layout/sizing diffs` |
| `validity: CAUTION` (any other reason) | `CONFIRM-REQUIRED — [caution reason]` |
| All of the above are clear | `AUTO-PROCEED` |

**After resolving GATE — persist manifest to session file**.

**Step 1 — write input JSON** (Write tool → `/tmp/vqa_manifest.json`). Fill in the actual values:

```json
{
  "zones": [
    {"name": "page-header",  "divergence": "HIGH", "priority": 1, "bg": "white-apparent", "excluded_reason": ""},
    {"name": "content-area", "divergence": "LOW",  "priority": 2, "bg": "off-white/gray-tinted", "excluded_reason": ""}
  ],
  "active_aspects": ["layout", "typography"],
  "special_flags": {"squircle_corners": false, "data_content_differs": false},
  "gate": "AUTO-PROCEED",
  "validity": "PROCEED",
  "focused_zones": []
}
```

Field reference:
- `zones`: every detected zone (including EXCLUDED and NONE). For EXCLUDED, set `excluded_reason`; for NONE, set `divergence: "NONE"`.
- `active_aspects`: only aspects marked ✓ or ⚠ in T5 (omit ✗).
- `gate` / `validity` / `focused_zones`: the resolved values from T7.

**Step 2 — execute and cleanup:**

```bash
python3 skills/sng-visual-qa/scripts/save_manifest.py --input /tmp/vqa_manifest.json && rm /tmp/vqa_manifest.json
```

---

### T8 — Conditional gate

Show the Scope Manifest to the user, then branch on the `GATE` value:

---

**If `GATE: AUTO-PROCEED`**

Show the manifest, then immediately add one line in `{communication_language}`:

> "Scope validado — iniciando análisis."

Proceed directly to `skills/sng-visual-qa/references/02-analysis.md`. Do not wait for user input.

The user can still interrupt before Phase 2 produces any output — if they do, treat their message as a modification request (see below).

---

**If `GATE: CONFIRM-REQUIRED — [reason]`**

Show the manifest with the blocking reason highlighted. Then ask in `{communication_language}` with options tailored to the specific reason:

> Adapt all messages below to `{communication_language}`.

*Data mismatch:*
> "The browser and Figma show different content ([note]). Layout and sizing analysis may be affected.
> **[A]** Continue — I will annotate the data dependency in affected findings
> **[B]** Cancel — re-capture the browser with data equivalent to Figma"

*Scale uncertain:*
> "The captures appear to be at different scales — estimated deltas may be inaccurate.
> **[A]** Continue with scale warning
> **[B]** Cancel — re-capture to resolve the scale difference"

*HOLD — any reason:*
> "Cannot continue: [hold reason].
> [Instruction on what to do to unblock]"

*INVALID — views don't match:*
> "The images do not correspond to the same view: the reference shows [X], the target shows [Y].
> Provide the correct URL or capture to continue."

**On user response to CONFIRM-REQUIRED:**
- **[A] / confirms** → proceed to `skills/sng-visual-qa/references/02-analysis.md`
- **Modifies scope** → update the manifest as instructed, re-evaluate `GATE`, show the change, then apply T8 again
- **[B] / cancels** → end the skill; summarise what needs to be fixed before retrying
