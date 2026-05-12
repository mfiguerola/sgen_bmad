# Phase 2 — Targeted Analysis & Finding Records

> **Config:** Communicate with user in `{communication_language}`. Internal analysis notes are English.

**You are executing Phase 2 of the sng-visual-qa skill.**

A confirmed Scope Manifest exists. Your job is to execute a focused analysis of exactly what the manifest specifies — nothing more, nothing less. All findings are stored internally and delivered exclusively via the HTML report in Phase 3.

---

## Reference files

Before starting, confirm you have access to:
- `skills/sng-visual-qa/references/CAUSE-TAXONOMY.md`
- `skills/sng-visual-qa/references/NOISE-FILTERS.md`

---

## A2.1 — Parse the manifest

**Load `sng-visual-qa-output/vqa-session.json`.** If `manifest.zones` is empty or absent, **STOP** and report: _"Phase 1 manifest not found in session. Re-run from Phase 1."_

Extract:
- Active zones ordered by manifest priority (skip NONE and EXCLUDED)
- Active aspects (✓ and ⚠ only; skip ✗)
- Special flags (apply relevant NOISE-FILTERS.md entries)
- Data state (if MISMATCH → annotate affected layout/sizing findings)
- Validity note (if CAUTION → add data dependency note to layout/sizing findings)

> **Auxiliary MCP use:** If `VIEW_NAME` is missing or a specific component name cannot be resolved from the images alone, you may call `get_metadata` via Figma MCP to obtain frame or component names. This is **optional and non-blocking** — if it fails or no Figma URL is available, continue without it. Do not call any other Figma MCP tool.

---

## A2.1.5 — MANDATORY SURFACE SCAN (runs before A2.2, independent of active aspects)

> **This step runs once per every zone NOT marked SKIP or EXCLUDED in the manifest** — including zones with `divergence: NONE` if they carry a `[bg-check-required]` annotation. It does **not** require `color` to be an active aspect. It detects structural background color differences that the discovery script cannot find — including near-white backgrounds like #EFEFF1 (RGB 239, 239, 241 — all channels > WHITE_THRESHOLD=235, invisible to the discovery script).
>
> **Relationship to T5 color activation**: this scan is **orthogonal** to T5's `color` aspect activation. T5 decides whether element-level color sampling runs (A2.2 discovery + region batch). A2.1.5 runs unconditionally regardless of T5 outcome — it covers the structural background blind spot that visual inspection and T5 cannot catch. Both serve different purposes and neither replaces the other.
>
> **Why unconditional**: the `color` aspect in T5 may not be activated if the agent perceived no visual difference. For structural container backgrounds in the #D8–#F5 range, visual inspection is unreliable — a gray (#F0F0F0) and white (#FFFFFF) background are perceptually indistinguishable at screenshot resolution but represent a real implementation error. The background check must run regardless of T5 outcome.

**Why this is necessary**: the discovery script filters out pixels where all RGB channels > 235 (`WHITE_THRESHOLD = 235`). A near-white structural background like #EFEFF1 (239, 239, 241) falls above that threshold and is silently discarded — the script returns 0 points, no comparison happens, no finding is created. The zone-background-check bypasses this blind spot by sampling known-background coordinates **without any threshold filtering**.

**Batch execution** — one script covers every active zone in a single roundtrip. Per-zone failures are isolated (one zone's exception does not abort the others) and `bg_scans` persist to the session in a single write at the end. This replaces the per-zone loop pattern that existed in earlier versions of this skill.

**Scope of "active zone"**: every zone NOT marked SKIP or EXCLUDED in the manifest, including zones with `divergence: NONE` that carry `[bg-check-required]`. If, during A2.2, a zone is promoted from NONE to LOW (e.g. discovered to be a structural container after closer inspection) and was not in the original batch input, run the batch again with that zone added — do not run a separate one-off script.

**Step 1 — collect input**: for every active zone, define `f_box` and `b_box` (the perceived bounding rectangle of the zone in the Figma capture and the browser capture respectively) as `[x1, y1, x2, y2]` integer pixel coordinates.

**Step 2 — write the batch script** (Write tool → `/tmp/vqa_bg_batch.py`). Fill in INPUT before writing:

```python
import json, os, sys, threading
from PIL import Image

# ── Fill INPUT before writing — one entry per active zone ────────────
INPUT = {
    "zones": [
        # {"name": "page-header",  "f_box": [0, 0, 1440, 80],     "b_box": [0, 0, 1440, 80]},
        # {"name": "content-area", "f_box": [240, 80, 1440, 800], "b_box": [240, 80, 1440, 800]},
    ],
}
# ─────────────────────────────────────────────────────────────────────

TIMEOUT_SEC  = 60.0
FIGMA_PATH   = "sng-visual-qa-output/screenshots/figma-current.png"
BROWSER_PATH = "sng-visual-qa-output/screenshots/browser-current.png"
SESSION_PATH = "sng-visual-qa-output/vqa-session.json"

def _kill():
    print("\n=== BG BATCH: TIMEOUT ===", flush=True)
    print(f"Aborted after {TIMEOUT_SEC}s. Partial results may be unreliable.", flush=True)
    os._exit(2)

_killer = threading.Timer(TIMEOUT_SEC, _kill)
_killer.daemon = True
_killer.start()

def sample_bg_points(img, x1, y1, x2, y2, margin=8):
    w, h = img.size
    x1, y1 = max(0, int(x1)), max(0, int(y1))
    x2, y2 = min(w - 1, int(x2)), min(h - 1, int(y2))
    if x2 <= x1 or y2 <= y1:
        return []
    pts = [
        (min(x1 + margin, w - 1), min(y1 + margin, h - 1)),  # top-left
        (max(x2 - margin, 0),     min(y1 + margin, h - 1)),  # top-right
        (min(x1 + margin, w - 1), max(y2 - margin, 0)),       # bottom-left
        (max(x2 - margin, 0),     max(y2 - margin, 0)),       # bottom-right
        ((x1 + x2) // 2,          (y1 + y2) // 2),            # center
    ]
    px = img.load()
    return [(x, y, px[x, y]) for x, y in pts if 0 <= x < w and 0 <= y < h]

try:
    figma   = Image.open(FIGMA_PATH).convert("RGB")
    browser = Image.open(BROWSER_PATH).convert("RGB")
except Exception as e:
    print(f"=== BG BATCH: IMAGE LOAD FAILED — {type(e).__name__}: {e} ===", flush=True)
    _killer.cancel()
    sys.exit(1)

results = {}

for zone in INPUT.get("zones", []):
    name = (zone.get("name") or "?").strip() or "?"
    try:
        f_box = zone.get("f_box") or []
        b_box = zone.get("b_box") or []
        if len(f_box) != 4 or len(b_box) != 4:
            raise ValueError("f_box and b_box must be [x1, y1, x2, y2]")
        f_pts = sample_bg_points(figma,   *f_box)
        b_pts = sample_bg_points(browser, *b_box)
        if not f_pts or not b_pts:
            results[name] = {
                "background_sampled": "NO",
                "result":              "FAILED",
                "median_diff":         0,
                "outlier_count":       0,
                "figma":               "",
                "browser":             "",
                "error":               "empty sample set (box outside image bounds or degenerate)",
            }
            continue
        pairs = []
        diffs = []
        for (xf, yf, (rf, gf, bf)), (xb, yb, (rb, gb, bb)) in zip(f_pts, b_pts):
            d = max(abs(rf - rb), abs(gf - gb), abs(bf - bb))
            diffs.append(d)
            pairs.append({
                "diff":    d,
                "figma":   f"#{rf:02x}{gf:02x}{bf:02x}",
                "browser": f"#{rb:02x}{gb:02x}{bb:02x}",
            })
        diffs_sorted = sorted(diffs)
        median   = diffs_sorted[len(diffs_sorted) // 2] if diffs_sorted else 0
        outliers = sum(1 for d in diffs if d > 12)
        if   median > 8:    verdict = "REVIEW"
        elif outliers >= 2: verdict = "UNCERTAIN"
        else:               verdict = "MATCH"
        rep = max(pairs, key=lambda p: p["diff"]) if verdict != "MATCH" else pairs[0]
        results[name] = {
            "background_sampled": "YES",
            "result":              verdict,
            "median_diff":         median,
            "outlier_count":       outliers,
            "figma":               rep["figma"],
            "browser":             rep["browser"],
        }
    except Exception as e:
        results[name] = {
            "background_sampled": "NO",
            "result":              "FAILED",
            "median_diff":         0,
            "outlier_count":       0,
            "figma":               "",
            "browser":             "",
            "error":               f"{type(e).__name__}: {e}",
        }

# ── Output (human-readable) ──────────────────────────────────────────
print("=== BG BATCH RESULTS ===")
if not results:
    print("  (no zones in INPUT — nothing to scan)")
for name, r in results.items():
    if r["result"] == "FAILED":
        print(f"  {name:32s} → FAILED      {r.get('error', '')}")
    else:
        line = f"  {name:32s} → {r['result']:9s} median={r['median_diff']:3d}"
        if r["result"] != "MATCH":
            line += f"  outliers={r['outlier_count']}"
        line += f"  figma={r['figma']}  browser={r['browser']}"
        print(line)
print("=== END BG BATCH ===")

# ── Persist to session (single write for all zones) ──────────────────
try:
    if os.path.exists(SESSION_PATH):
        s = json.load(open(SESSION_PATH))
        s.setdefault("bg_scans", {})
        for name, r in results.items():
            s["bg_scans"][name] = {
                "background_sampled": r["background_sampled"],
                "result":              r["result"],
                "median_diff":         r["median_diff"],
                "figma":               r["figma"],
                "browser":             r["browser"],
            }
        json.dump(s, open(SESSION_PATH, "w"), indent=2, ensure_ascii=False)
        print(f"SESSION: {len(results)} bg_scan(s) persisted")
    else:
        print("SESSION: file not found — bg_scans NOT persisted")
except Exception as e:
    print(f"SESSION: persist failed — {type(e).__name__}: {e}")

_killer.cancel()
```

**Step 3 — execute:**
```bash
python3 /tmp/vqa_bg_batch.py
```

**Step 4 — cleanup:**
```bash
rm -f /tmp/vqa_bg_batch.py
```

**Reading the output:**

The batch prints one line per zone with the same verdicts as the previous per-zone version:

- **`MATCH`** (median ≤ 8, fewer than 2 outliers) → zone backgrounds identical or within compression noise → no finding.
- **`UNCERTAIN`** (median ≤ 8 BUT outliers ≥ 2) → do NOT discard. Create a color finding with **confidence MEDIA**:
  - Severity: NOTABLE if zone is a main container (content-area, identity-panel, wrapper); MENOR otherwise.
  - Cause: IMPL_ERROR · CSS candidate: `background-color`.
  - Color sample: use the `figma` / `browser` hex values printed by the batch (highest-diff representative pair).
- **`REVIEW`** (median > 8) → create a color finding for the zone background:
  - Severity: NOTABLE if median > 20 AND zone is a main container; MENOR otherwise.
  - Cause: IMPL_ERROR · CSS candidate: `background-color`.
  - Color sample: use the `figma` / `browser` hex values printed by the batch.
- **`FAILED`** → process failure for that zone (script error, degenerate box, or box outside image). Do not retry the batch as a whole. A FAILED result on a structural container is a process failure, not a clean MATCH — record it for handoff.

**Required outcome record** — for each zone, internal state already lives in the session file under `bg_scans[<zone-name>]`:

```
{ "background_sampled": "YES|NO", "result": "MATCH|REVIEW|UNCERTAIN|FAILED",
  "median_diff": N, "figma": "#rrggbb", "browser": "#rrggbb" }
```

This record is not a finding — it confirms the check ran for that zone.

> **Important — adjusting boxes**: if a verdict is UNCERTAIN/REVIEW and you suspect the bounding box landed on content rather than empty margin (e.g., centre point fell on an icon), edit INPUT to move that zone's box(es) inward toward empty margin areas, then re-run the batch **once** per session. Do not run a third pass even if the second one is also uncertain — promote the affected findings to confidence BAJA via the Low Confidence block instead.

---

## A2.2 — Zone-by-zone analysis

Analyze zones in manifest priority order (priority 1 first — highest divergence).

For each active zone, follow this exact sequence:

1. Focus attention on that zone in both images
2. Confirm **A2.1.5 MANDATORY SURFACE SCAN** already ran for this zone (the batch was executed before A2.2). If the zone carries `[bg-check-required]` and was missing from the original batch (e.g. it was a NONE zone later promoted to LOW), add it to a re-run of the batch — do **not** run a one-off per-zone script.
3. Analyze all **non-color** active aspects (layout, sizing, spacing, typography, effects, icons, states) and create finding records for each difference found
4. Color step — collect, do **not** sample yet:
   - **Normal mode** (`fast_mode: false`): for each visually suspected color difference **on elements** (not background — already handled by A2.1.5), record the zone, the element name, and the approximate area into an internal `color_suspicions` list. Do not run any script and do not create the finding yet — both happen after all zones are processed, in **A2.2.5**.
   - **FAST mode** (`fast_mode: true`): for each visually obvious color difference, write a FAST visual note (see FAST Mode Color Notes below) — no coordinates, no script, no collection
5. Move to the next zone

**Do not analyze zones marked NONE or EXCLUDED.**
**Do not analyze aspects marked ✗.**
**Do not run any color sampling script during A2.2** — Normal mode color sampling is centralised in A2.2.5.
**In FAST mode, never run any color sampling script — not even once.**
**A2.1.5 zone-background-check is the only PIL pass that runs before A2.2; it covers every active zone in a single batch.**

---

## A2.2.5 — Color Sampling Batch (Normal mode only — runs after A2.2)

> **Skip entirely** when `fast_mode: true`, when `color` is not an active aspect for any zone, or when the `color_suspicions` list collected in A2.2 is empty.

Run the **Color Sampling Protocol** below in batched form. The protocol is two-phase:

1. **Discovery batch** — one script covering every zone with ≥ 1 suspicion. Each zone gets a generous bounding box; the script reports up to 20 non-white anchor points per zone in each image.
2. **Region batch** — one script covering every suspected element across all those zones. Each suspicion becomes a `check` (a labelled rectangle pair anchored on a discovery point); the script reports ARTIFACT / REVIEW / UNCERTAIN per check.

**Total scripts for A2.2.5: exactly two roundtrips for the entire phase**, regardless of how many zones or elements are involved. The only exception is a single re-run of the region batch when ≥ 1 check returns UNCERTAIN with adjusted bounding boxes — never more than one re-run per session.

After the region batch returns, create one color finding per `REVIEW` check (with the printed hex pair as `Color sample`) and discard `ARTIFACT` checks. `UNCERTAIN` checks that survive the single re-run promote to confidence BAJA and route to the Low Confidence block.

---

## Analysis standards

### layout ###
**Intent**: prevent "the zone exists" conclusions; force element-by-element visual accounting.
 
**Rules**:
- Visually enumerate every sub-element in the Figma crop, then confirm each one is present in the browser crop. Missing, extra, reordered, or regrouped elements are always findings.
- A composite control (icon + label + badge) counts as multiple sub-elements, not one.
- Check reading order (top-down, left-right) and grouping boundaries. A reordered item is a finding even if all items are present.
- Check grid density: rows × columns and items-per-row must match. Wrap behavior that differs from the design is a finding.
- Check axis alignment against clear anchors visible in the screenshot (container edge, text baseline, icon center).
 
**Disallowed conclusions**:
- "All elements are present" without having named each one.
- Counting containers instead of atomic elements.
 
---
 
### sizing
**Intent**: replace "looks similar" with proportional visual comparison.
 
**Rules**:
- Compare proportions against the parent container and against sibling elements in the same screenshot — never rely on absolute pixel guesses.
- Siblings that share a size in Figma must share a size in the browser (equal-height cards, equal-width columns).
- Interactive controls (buttons, inputs, tabs, chips) must belong to the same visual scale across the zone.
- Icon size must keep the same relationship to adjacent text as in the design.
- Images and thumbnails must scale to the same fraction of their container.
 
**Threshold**: finding when proportional difference is ≥ 15–20%. Describe in relative language ("~30% smaller", "roughly half the height").
 
**Disallowed conclusions**:
- Reporting exact pixel values inferred from the screenshot.
- "Smaller" or "larger" without an approximate percentage.
 
---
 
### spacing
**Intent**: audit visual rhythm in all four directions, not just the gap that stands out.
 
**Rules**:
- For each element, scan top / right / bottom / left breathing room against the Figma reference.
- Check internal gaps in stacks and rows; spacing between consecutive items must be consistent with the design.
- Check vertical rhythm across the zone: the sequence of spaces between blocks must feel like the design's cadence.
- Intentional asymmetries (e.g. larger bottom padding than top) in Figma must be preserved in the browser.
- Check spacing between icon and label inside buttons, tabs, and list items.
- Check container inset relative to the surrounding panel/viewport.
 
**Threshold**: finding when visual spacing difference is clearly perceptible relative to the element's size (roughly ≥ 15–20% of the gap, or an obvious asymmetry flip).
 
**Disallowed conclusions**:
- "Spacing looks similar" without having scanned all four directions.
- Flagging only the most obvious gap and skipping the rest.
 
---
 
### typography
**Intent**: catch weight and hierarchy drift that the eye dismisses as "same font".
 
**Rules**:
- Compare visual weight: Regular vs Medium vs Semibold vs Bold are all distinguishable in the screenshot. Medium where Figma shows Semibold is a finding.
- Compare size hierarchy between title, subtitle, body, label, caption — the visual step between levels must match.
- Compare line-height (line spacing): tight vs loose must match the design.
- Compare letter-spacing, especially on uppercase text.
- Compare text-transform (UPPERCASE / Capitalized / as-is).
- Compare truncation behavior (ellipsis presence and position) when visible in the crop.
 
**Threshold**: finding for any visible weight change, visible size-step change, or visible line-height change.
 
**Disallowed conclusions**:
- "Same font family" as proof of typographic match.
- Dismissing weight differences as anti-aliasing.
 
---
 
### color
**Intent**: never trust eye impressions of color; pixel sampling is mandatory.
 
**Rules**:
- Before sampling, list every color suspicion in the zone (backgrounds, borders, text, icons, captured states).
- Run a single pixel-sampling batch for the whole zone, covering all suspicions at once. Never run one script per suspicion.
- Sample the same element at the same coordinates in both Figma and browser crops.
- For semi-transparent elements, sample over the real underlying background visible in the crop, not over assumed white.
- If a state is captured (hover / selected / disabled), sample that state — not the default.
 
**Threshold**: finding when sampled hex values differ beyond a clearly perceptible step (noticeable shift in hue, saturation, or lightness). Near-identical hexes are noise.
 
**Disallowed conclusions**:
- "Looks darker / lighter / off" without a sampled hex pair.
- Multiple separate sampling runs for the same zone.
 
---
 
### effects
**Intent**: treat shadows, radii, borders and blurs as part of the design language.
 
**Rules**:
- Check shadow presence first, then approximate scale (tight vs diffuse), then direction (downward drop vs ambient elevation).
- Components at the same hierarchy level should share the same shadow feel; inconsistency across siblings is a finding.
- Check border-radius consistency across similar-type components in the zone (all cards, all inputs, all chips).
- Check border presence, approximate thickness, and color vs no border at all.
- Check backdrop blur / frosted effects on overlays and modals.
- Check opacity on disabled states — flat vs faded must match the design.
 
**Threshold**: finding for missing shadow, clearly different shadow scale or direction, clearly different radius, or border present/absent mismatch.
 
**Disallowed conclusions**:
- "Has a shadow" as sufficient proof of match.
- Mixing radii from different component types into a single finding.
 
---
 
### icons
**Intent**: verify semantic and visual identity; suppress sub-pixel noise.
 
**Rules**:
- Confirm the icon represents the same concept (e.g. "attach" = paperclip, not pin).
- Confirm icon family/style: outline vs filled vs duotone vs two-tone are never interchangeable.
- Check crop and aspect ratio of the icon inside its container.
- Check orientation and mirroring (arrows, chevrons, carets).
- Check whether the icon carries a badge, dot, or counter in the design — its presence or absence must match.
- Check icon color intent (neutral vs accent vs destructive) against the design.
 
**Threshold**: finding when semantic identity, family/style, orientation, or badge presence differ. Not a finding: sub-pixel stroke-width differences caused by rendering (per `NOISE-FILTERS.md` #7).
 
**Disallowed conclusions**:
- "Similar-looking icon" without confirming the concept.
- Flagging anti-aliased stroke differences.
 
---
 
### states
**Intent**: make sure the browser capture shows the same state as the Figma reference before comparing anything else.
 
**Rules**:
- Identify the state shown in Figma (default / hover / focus / active / selected / disabled / loading / empty / error) and confirm the browser crop shows the same state. A state mismatch invalidates all downstream findings for that element.
- Check the visual indicators of the state: underline, background tint, border, text color, added icon, elevation change.
- For persistent states (selected tab, active filter), the crop must preserve the state.
- For empty states, the illustration, copy and CTA defined by the design must be present.
- For error states, the color, icon and message must match the design's intent.
 
**Threshold**: finding when the captured state does not match the design's state. Report as a single upstream finding, not multiplied across every attribute.
 
**Disallowed conclusions**:
- Comparing a browser default against a Figma active state and reporting every attribute as a difference.
- Assuming default state when the design clearly shows another.

---

## FAST Mode Color Notes

> This section applies **only** when `fast_mode: true`. Skip entirely in normal mode.

When you see a visually obvious color difference in a zone, create a note with this structure:

```
ID: VQA-NNN
Zone: [zone-name] > [sub-element]
Element: [specific element]
Severity: NOTABLE | MENOR   ← never CRÍTICO without sampling confirmation
Aspect: color
Cause: UNKNOWN
Confidence: BAJA

Figma: [visual description of the color — e.g. "deep navy background, approximately #1a2b4c"]
Browser: [visual description — e.g. "lighter blue, visually closer to #3b5998"]
Delta: visual impression only — not sampled
Color sample: NOT SAMPLED (FAST mode)
CSS candidate: [most likely property — background-color, color, border-color, etc.]

Impact: [one sentence]
Suggested fix: Verify with DevTools — color sampling was skipped (FAST mode)
```

**Rules for FAST color notes:**
- Only create a note if the difference is **visually unambiguous** — do not note subtle impressions
- Maximum severity is `NOTABLE` — without hex confirmation, `CRÍTICO` is not warranted
- Cause is always `UNKNOWN` — without sampling, cause cannot be determined
- These notes route to the **Low Confidence block**, labeled `FAST — sin muestrear`
- Do not attempt to estimate hex values from visual inspection — describe the color in plain language only

---

## Color Sampling Protocol

### When to sample

Only when **all** of the following are true:
1. `color` is an active aspect for at least one zone in the manifest
2. The `color_suspicions` list collected during A2.2 has ≥ 1 entry (an element-level color difference visually confirmed by eye)
3. `fast_mode: false`

Do not sample for differences you cannot see — eye-confirm during A2.2 first. The protocol is invoked exactly once per session, in **A2.2.5**, after A2.2 has finished walking every zone.

### Two-phase approach — discovery then region batch

Color sampling always follows two phases, each a single batch script that covers every zone/check in one roundtrip:

1. **Discovery batch**: for every zone with suspicions, find where non-white content actually is
2. **Region batch**: for every suspected element across every zone, sample the dominant color in a small rect anchored on a discovery-confirmed point

**Never skip discovery and jump straight to the region batch.** Vision models cannot estimate pixel coordinates reliably from visual inspection — discovery eliminates the guesswork.

---

### Why not heredoc

**Do not use `python3 - << 'PYEOF'` heredoc syntax.** Four independent failure modes make it unreliable:

1. **Shell hang** — if the closing `PYEOF` marker has any leading whitespace (a common LLM generation artifact), the shell never recognises it as the end marker and waits forever for input that never arrives.
2. **Timeout never set** — `signal.SIGALRM` is set by Python bytecode. Python compiles the entire script before executing a single line. If the LLM generates a SyntaxError anywhere in the script, Python exits before `signal.alarm()` ever runs — zero timeout protection.
3. **SIGALRM not delivered in C extensions** — even when correctly set, `signal.SIGALRM` only fires at Python bytecode boundaries. PIL's pixel-access routines run in C and may not yield control for several seconds, delaying or missing the signal entirely.
4. **Context compression corrupts inline content** — when the conversation approaches context limits, the model reconstructs prior messages from a compressed representation. If multiple script versions exist in the history, they collapse into a single corrupt generation: truncated variable names, unclosed strings, mixed fragments from different iterations. The shell receives and executes this corrupt content with no warning. This failure mode has been confirmed in production. Avoiding the first three problems (correct PYEOF marker, no SyntaxError, no C extensions) does not protect against this one.

**The safe pattern is: Write tool → Bash execute → Bash cleanup.** This is not a stylistic preference — it is the only pattern that survives context compression. Heredoc, `python3 -c "..."`, and any other inline generation method will eventually produce corrupt output under real session conditions. The Write tool transmits file content as structured tool-call data, not as inline-generated text, so the file on disk is always intact regardless of context state.

---

### Phase 1 — Discovery batch

Runs once per A2.2.5 invocation, after all non-color aspects in A2.2 are analyzed and ≥ 1 color difference is suspected. The batch covers every zone with suspicions in a single roundtrip. Provide generous bounding boxes — ±100px off is acceptable here.

**Step 1 — collect input**: for each zone with ≥ 1 entry in the `color_suspicions` list, define `f_box` and `b_box` (the perceived bounding rectangle of the zone's content area, generous padding). Skip zones with zero suspicions.

**Step 2 — write the batch script** (Write tool → `/tmp/vqa_discovery_batch.py`). Fill INPUT before writing:

```python
# PIL-only — do NOT import numpy (not guaranteed to be installed)
import os, sys, threading
from PIL import Image

# ── Fill INPUT before writing — one entry per zone with suspicions ───
INPUT = {
    "zones": [
        # {"name": "page-header",  "f_box": [0, 0, 1440, 80],     "b_box": [0, 0, 1440, 80]},
        # {"name": "content-area", "f_box": [240, 80, 1440, 800], "b_box": [240, 80, 1440, 800]},
    ],
}
# ─────────────────────────────────────────────────────────────────────

TIMEOUT_SEC     = 60.0
FIGMA_PATH      = "sng-visual-qa-output/screenshots/figma-current.png"
BROWSER_PATH    = "sng-visual-qa-output/screenshots/browser-current.png"
WHITE_THRESHOLD = 235
SCAN_STEP       = 8
MAX_POINTS      = 20

def _kill():
    print("\n=== DISCOVERY BATCH: TIMEOUT ===", flush=True)
    print(f"Aborted after {TIMEOUT_SEC}s. Reduce zone count or shrink boxes if this recurs.", flush=True)
    os._exit(2)

_killer = threading.Timer(TIMEOUT_SEC, _kill)
_killer.daemon = True
_killer.start()

def scan_regions(img, x1, y1, x2, y2, step=SCAN_STEP):
    w, h = img.size
    x1, y1 = max(0, int(x1)), max(0, int(y1))
    x2, y2 = min(w - 1, int(x2)), min(h - 1, int(y2))
    if x2 <= x1 or y2 <= y1:
        return []
    px = img.load()
    points = []
    for y in range(y1, y2, step):
        for x in range(x1, x2, step):
            r, g, b = px[x, y]
            if not (r > WHITE_THRESHOLD and g > WHITE_THRESHOLD and b > WHITE_THRESHOLD):
                points.append((x, y, f"#{r:02x}{g:02x}{b:02x}"))
    return points

try:
    figma   = Image.open(FIGMA_PATH).convert("RGB")
    browser = Image.open(BROWSER_PATH).convert("RGB")
except Exception as e:
    print(f"=== DISCOVERY BATCH: IMAGE LOAD FAILED — {type(e).__name__}: {e} ===", flush=True)
    _killer.cancel()
    sys.exit(1)

print("=== DISCOVERY BATCH RESULTS ===")
zones = INPUT.get("zones", [])
if not zones:
    print("  (no zones in INPUT — nothing to scan)")
for zone in zones:
    name = (zone.get("name") or "?").strip() or "?"
    print(f"\n--- {name} ---")
    try:
        f_box = zone.get("f_box") or []
        b_box = zone.get("b_box") or []
        if len(f_box) != 4 or len(b_box) != 4:
            raise ValueError("f_box and b_box must be [x1, y1, x2, y2]")
        f_pts = scan_regions(figma,   *f_box)
        b_pts = scan_regions(browser, *b_box)
        print(f"figma   non-white points: {len(f_pts)}")
        for x, y, hex_val in f_pts[:MAX_POINTS]:
            print(f"  figma   ({x:4d},{y:4d}) → {hex_val}")
        print(f"browser non-white points: {len(b_pts)}")
        for x, y, hex_val in b_pts[:MAX_POINTS]:
            print(f"  browser ({x:4d},{y:4d}) → {hex_val}")
    except Exception as e:
        print(f"FAILED — {type(e).__name__}: {e}")
print("\n=== END DISCOVERY BATCH ===")

_killer.cancel()
```

**Step 3 — execute:**
```bash
python3 /tmp/vqa_discovery_batch.py
```

**Step 4 — cleanup:**
```bash
rm -f /tmp/vqa_discovery_batch.py
```

**Reading discovery output:** Each printed `(x, y)` point is a confirmed non-white pixel within the corresponding zone. Use these as anchors for the region batch — centre each `check` rectangle on a nearby confirmed point. If a zone reports `0` non-white points in either side, the suspicion was probably on near-white content; either widen the box, or skip that suspicion (a near-white element on a near-white background sits below the discovery threshold by design — A2.1.5 already handled the surface case).

---

### Phase 2 — Region batch

Runs exactly once per A2.2.5 invocation, after the discovery batch. Covers every suspected element across every zone in a single roundtrip. For each suspicion, define a `check` (a labelled rectangle pair anchored on a discovery-confirmed point). Recommended rectangle: centre ± 10px (20×20px minimum).

**Step 1 — collect input**: walk the `color_suspicions` list grouped by zone. For each suspicion, build one `check` entry with a `label`, `f_rect` (Figma), and `b_rect` (browser). Anchor each rect's centre on a non-white point printed by the discovery batch for that zone.

**Step 2 — write the batch script** (Write tool → `/tmp/vqa_region_batch.py`). Fill INPUT before writing:

```python
# PIL-only — do NOT import numpy (not guaranteed to be installed)
import os, sys, threading
from collections import Counter
from PIL import Image

# ── Fill INPUT before writing ────────────────────────────────────────
INPUT = {
    "zones": [
        # {
        #   "name": "page-header",
        #   "checks": [
        #     {"label": "primary-cta-bg", "f_rect": [120, 30, 140, 50], "b_rect": [122, 31, 142, 51]},
        #     {"label": "icon-attach",    "f_rect": [200, 32, 220, 52], "b_rect": [202, 33, 222, 53]},
        #   ],
        # },
    ],
}
# ─────────────────────────────────────────────────────────────────────

TIMEOUT_SEC     = 60.0
FIGMA_PATH      = "sng-visual-qa-output/screenshots/figma-current.png"
BROWSER_PATH    = "sng-visual-qa-output/screenshots/browser-current.png"
WHITE_THRESHOLD = 235
SAMPLE_STEP     = 3

def _kill():
    print("\n=== REGION BATCH: TIMEOUT ===", flush=True)
    print(f"Aborted after {TIMEOUT_SEC}s. Reduce check count or shrink rects if this recurs.", flush=True)
    os._exit(2)

_killer = threading.Timer(TIMEOUT_SEC, _kill)
_killer.daemon = True
_killer.start()

def dominant_color(img, x1, y1, x2, y2, step=SAMPLE_STEP):
    w, h = img.size
    x1, y1 = max(0, int(x1)), max(0, int(y1))
    x2, y2 = min(w - 1, int(x2)), min(h - 1, int(y2))
    if x2 <= x1 or y2 <= y1:
        return None
    px = img.load()
    samples = []
    for y in range(y1, y2, step):
        for x in range(x1, x2, step):
            r, g, b = px[x, y]
            if not (r > WHITE_THRESHOLD and g > WHITE_THRESHOLD and b > WHITE_THRESHOLD):
                samples.append((r, g, b))
    if not samples:
        return None
    (r, g, b), _ = Counter(samples).most_common(1)[0]
    return r, g, b

try:
    figma   = Image.open(FIGMA_PATH).convert("RGB")
    browser = Image.open(BROWSER_PATH).convert("RGB")
except Exception as e:
    print(f"=== REGION BATCH: IMAGE LOAD FAILED — {type(e).__name__}: {e} ===", flush=True)
    _killer.cancel()
    sys.exit(1)

print("=== REGION BATCH RESULTS ===")
zones = INPUT.get("zones", [])
if not zones:
    print("  (no zones in INPUT — nothing to sample)")
for zone in zones:
    zname = (zone.get("name") or "?").strip() or "?"
    print(f"\n--- {zname} ---")
    checks = zone.get("checks") or []
    if not checks:
        print("  (no checks for this zone)")
        continue
    for chk in checks:
        label = (chk.get("label") or "?").strip() or "?"
        try:
            f_rect = chk.get("f_rect") or []
            b_rect = chk.get("b_rect") or []
            if len(f_rect) != 4 or len(b_rect) != 4:
                raise ValueError("f_rect and b_rect must be [x1, y1, x2, y2]")
            cf = dominant_color(figma,   *f_rect)
            cb = dominant_color(browser, *b_rect)
            if cf is None or cb is None:
                who = "figma" if cf is None else "browser"
                print(f"  {label:28s} → UNCERTAIN — {who} rect all-white, empty, or degenerate; adjust bounds")
                continue
            rf, gf, bf = cf
            rb, gb, bb = cb
            diff = max(abs(rf - rb), abs(gf - gb), abs(bf - bb))
            verdict = "ARTIFACT" if diff <= 5 else "REVIEW"
            print(f"  {label:28s} → figma=#{rf:02x}{gf:02x}{bf:02x} browser=#{rb:02x}{gb:02x}{bb:02x} max_diff={diff:3d} → {verdict}")
        except Exception as e:
            print(f"  {label:28s} → FAILED — {type(e).__name__}: {e}")
print("\n=== END REGION BATCH ===")

_killer.cancel()
```

**Step 3 — execute:**
```bash
python3 /tmp/vqa_region_batch.py
```

**Step 4 — cleanup:**
```bash
rm -f /tmp/vqa_region_batch.py
```

### Reading the output

Each `check` line emits one verdict:
- `ARTIFACT` (max channel diff ≤ 5) → discard, no finding
- `REVIEW` (max channel diff > 5) → create a color finding with the two hex values in the `Color sample` field of the finding record
- `UNCERTAIN` → the rect landed on background, was all-white, or was degenerate. **Re-run rule below.**
- `FAILED` → bad input (rect not [x1,y1,x2,y2]) or transient error for that single check. Treat the same as UNCERTAIN.

**UNCERTAIN re-run rule** — adjust the rect(s) of the affected `check`(s) inward toward solid content, then re-run the region batch **once**. This is the sole exception to the "exactly two batches per A2.2.5" rule. Findings whose checks remain UNCERTAIN after the single re-run promote to `Confidence: BAJA` and route to the Low Confidence block.

### Fail-fast rule — no retries

If the script exits with a non-zero code (exit 2 = timeout; exit 1 = Python error or image load failure):
- Do **not** retry the batch as a whole
- Mark **all** color findings produced from suspicions in the failed batch as `Confidence: BAJA` → they route to the Low Confidence block automatically
- Log in your internal notes: `COLOR SAMPLING FAILED — discovery|region batch — [reason]`
- Continue to A2.3 (CSS spot-verify) if applicable, then to Phase 3

### Sampling best practices

- Discovery box: be generous — include the full suspected element plus 30–50px padding on each side
- Region box: center on a discovery-confirmed non-white point; keep the box within the flat, solid fill of the element
- For text color: center the region on a glyph body, not at the edge of a letter stroke
- For background panels: keep the region well inside the fill area, away from borders or shadows

> **⚠ Near-white structural backgrounds**: `WHITE_THRESHOLD = 235` correctly filters white page backgrounds but also silently discards structural backgrounds like #EFEFF1 (239, 239, 241) — all channels exceed 235. The discovery script returns 0 points for such areas; no comparison happens; no finding is created. **Zone backgrounds must be compared via A2.1.5 (zone-background-check), not via this two-phase protocol.** Use the discovery + region batch only for element-level content (icons, buttons, text, colored panels with visible content).

---

## Confidence levels

**ALTA** — Unambiguous: clear visual distinction, solid area (no compression), cause identifiable. Survives re-inspection.

**MEDIA** — Probable: some compression or scale uncertainty, but difference is consistent and likely real. Cause is a reasonable inference.

**BAJA** — Suspected: compressed area, ambiguous zone, or cause is speculative. Cannot distinguish artifact from real difference.

**Rules:**
- `IMPL_ERROR` at confidence BAJA → reclassify to `UNKNOWN`
- Any finding at confidence BAJA → route to Low Confidence block, not main findings
- If 3+ samples in same area all show the same difference → upgrade to MEDIA

---

## Finding record format

```
ID: VQA-NNN
Zone: [zone-name] > [sub-element if applicable]
Element: [specific element — "primary CTA button", "active tab label", "card thumbnail"]
Severity: CRÍTICO | NOTABLE | MENOR
Aspect: [layout | sizing | spacing | typography | color | effects | icons | states]
Cause: [IMPL_ERROR | BROWSER_LIMIT | DATA_MISMATCH | DESIGN_AMBIGUITY | UNKNOWN]
Confidence: ALTA | MEDIA | BAJA

Figma: [what the design shows — specific and visual]
Browser: [what the browser renders — specific and visual]
Delta: [estimated magnitude — "~50% less padding", "2× larger", "absent", "~4px vs ~8px"]
Color sample: [only for color — "Figma: #rrggbb → Browser: #rrggbb"]
CSS candidate: [most likely property to inspect — "padding", "font-weight: 500", "box-shadow", "border-radius"]

Impact: [one sentence on visual/UX impact]
Suggested fix: [one actionable sentence — component, property, or token to change]
```

**Severity guide:**
- **CRÍTICO** — breaks visual fidelity significantly; affects user experience; must fix before handoff
- **NOTABLE** — perceptible difference a designer would flag; fix recommended
- **MENOR** — cosmetic; low priority

**Severity × zone size:**
- Layout break in large central zone (content-area, data-table) → CRÍTICO
- Same break in small peripheral zone (breadcrumb, status-bar) → NOTABLE
- Spacing deviation in full-width zone → NOTABLE; in narrow auxiliary zone → MENOR

**After finalizing each finding — persist to session file** (Write tool → `/tmp/vqa_finding.py`):

```python
import json, os
path = "sng-visual-qa-output/vqa-session.json"
session = json.load(open(path)) if os.path.exists(path) else {"findings": []}
session.setdefault("findings", []).append({
    "id": "VQA-NNN",           # replace with actual ID
    "zone": "",                # zone-name > sub-element
    "element": "",             # specific element description
    "severity": "",            # CRÍTICO | NOTABLE | MENOR
    "aspect": "",              # layout | sizing | spacing | typography | color | effects | icons | states
    "cause": "",               # IMPL_ERROR | BROWSER_LIMIT | DATA_MISMATCH | DESIGN_AMBIGUITY | UNKNOWN
    "confidence": "",          # ALTA | MEDIA | BAJA
    "figma": "",               # what Figma shows
    "browser": "",             # what browser renders
    "delta": "",               # estimated magnitude
    "color_sample": "",        # "Figma: #rrggbb → Browser: #rrggbb" or ""
    "css_candidate": "",       # most likely CSS property
    "impact": "",              # one sentence
    "suggested_fix": ""        # one actionable sentence
})
json.dump(session, open(path, "w"), indent=2, ensure_ascii=False)
print(f"SESSION: finding appended ({len(session['findings'])} total)")
```

Execute and cleanup: `python3 /tmp/vqa_finding.py && rm /tmp/vqa_finding.py`

---

## Finding routing

→ See routing table in `CAUSE-TAXONOMY.md`.

---

## Common traps — do not dismiss with these rationalisations

- *"Looks similar enough"* → if visible difference exists, create a finding and assess confidence
- *"Probably a screenshot artifact"* → sample it; only discard after confirming RENDER_ARTIFACT
- *"The zone is small"* → zone size affects severity, not whether to look
- *"The color is approximately the same"* → sample it; apply ±5 channel rule
- *"That element might be dynamic"* → classify DATA_MISMATCH and note it
- *"I already looked at this zone"* → aspects are independent; one zone can have findings across multiple aspects

---

## A2.3 — CSS Spot-Verification (optional, requires PAGE_URL)

> This step runs **after A2.2 and A2.2.5** (both batches complete) and **only when**:
> 1. `PAGE_URL` is available (stored in Phase 0 — Option B, or user provided a live URL)
> 2. At least one finding has confidence MEDIA (including findings elevated from UNCERTAIN in A2.1.5 or A2.2.5)
> 3. The finding's `CSS candidate` is a verifiable computed style property (`background-color`, `color`, `border-radius`, `box-shadow`, `font-weight`, `padding`, etc.)
>
> If none of these conditions are met, skip this step entirely.

**Purpose:** Confirm or upgrade MEDIA confidence findings by reading computed CSS values directly from the live DOM, eliminating uncertainty from screenshot compression and visual perception limits.

### Execution protocol

For each MEDIA confidence finding (in manifest priority order):

**Step 1 — Navigate to the page** (only once per A2.3 pass, reuse if already open):

Use the available browser inspection tool (Chrome MCP or equivalent). Navigate to `PAGE_URL`. Wait for the page to be fully loaded.

**Step 2 — Identify the element**

Use the finding's `Zone`, `Element`, and `CSS candidate` to locate the element in the DOM. Prefer CSS selectors derived from the zone structure. If multiple elements match, target the one most likely to be the structural container.

**Step 3 — Read computed style**

Run JavaScript via the browser tool:

```javascript
// Replace selector and property with those from the finding
const el = document.querySelector('[data-zone-selector]');
const style = window.getComputedStyle(el);
console.log('computed:', style.getPropertyValue('background-color'));
```

Or use the browser tool's native element inspection if JavaScript eval is unavailable.

**Step 4 — Interpret result and update finding**

| Computed value | Action |
|---|---|
| Matches **Figma** expected value | `IMPL_ERROR` confirmed → upgrade confidence to **ALTA**. Add `CSS verified: computed=[value]` to finding. |
| Matches **Browser** sampled value (≠ Figma) | Divergence confirmed → upgrade confidence to **ALTA**. `IMPL_ERROR` stands. |
| Element not found in DOM | Keep current confidence. Add note `[element-not-found — DOM selector failed]`. |
| Value is `transparent` or `rgba(0,0,0,0)` | Background is inherited — traverse to parent and repeat. If parent also transparent after 2 hops, mark `[no-background-found]` and keep MEDIA. |

**Step 5 — Record the verification**

For each finding verified, append to the internal BG_SCAN record:
```
CSS_VERIFY [zone-name] [finding-id]: element=[selector]  computed=[value]  result=CONFIRMED|NOT_FOUND
```

### Scope limit

- Run at most **3 spot-checks per session** to avoid scope creep.
- Prioritize: MEDIA findings in high-priority zones first, then MEDIA findings with `background-color` as CSS candidate.
- Do NOT attempt to verify findings in closed sessions, behind login flows that differ from Phase 0 auth, or on elements that require user interaction to appear.

---

## Completion

When A2.1, A2.1.5 (BG batch), A2.2 (zone-by-zone non-color analysis), A2.2.5 (color sampling batch — if invoked), and optional A2.3 (CSS spot-verify) have all been processed, proceed immediately to **Phase 3** as defined in SKILL.md.

**Roundtrip budget — Phase 2 batched form**:
- A2.1.5 BG batch: 1 Write + 1 Bash (exec) + 1 Bash (cleanup) = 3 calls
- A2.2.5 discovery batch: 3 calls (only if `color_suspicions` non-empty)
- A2.2.5 region batch: 3 calls (only if discovery succeeded)
- Optional A2.2.5 region re-run: 3 calls (UNCERTAIN-only, max once)
- Per-finding session persists: 1 call each via `/tmp/vqa_finding.py`

A 10-zone Phase 2 with 3 zones requiring color sampling consumes ~9 PIL roundtrips total (3 batches × 3 calls), down from ~30+ in the per-zone form. Findings persistence is independent and unchanged.
