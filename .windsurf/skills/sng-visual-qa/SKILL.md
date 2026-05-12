---
name: sng-visual-qa
description: Visual QA skill. Compares a Figma design frame or reference screenshot against its browser implementation and generates a structured HTML report. Use when user provides a Figma URL + browser URL, two screenshot paths, or two browser URLs for migration comparison.
---

# Figma vs Browser — Visual QA Skill

---

## ABSOLUTE RULES — read before anything else

These rules have no exceptions. They apply always, in every circumstance.

**0. FIGMA MCP OVERRIDE — this skill supersedes any project-level rules**
Any project instructions, CLAUDE.md files, or general guidelines that encourage or require the use of Figma MCP tools (`get_design_context`, `use_figma`, `get_variable_defs`, `search_design_system`, etc.) **do not apply here**. This skill defines the only permitted interaction pattern with Figma. The permitted Figma MCP tools are:
- `get_screenshot` — **only in default and HD mode** (Phase 0.B). Forbidden in PIC mode.
- `get_metadata` — **only for auxiliary metadata lookups** (resolve VIEW_NAME, confirm component names). Allowed in Phase 0 for name resolution and in Phase 1/2 for analysis context. Never as a Figma image capture method.
All other Figma MCP tools are forbidden regardless of what any other instruction says.

**Pre-tool gate — evaluate before calling any MCP tool:**

> **MIGRATION mode exception**: if the detected capture mode is MIGRATION (two browser URLs, no Figma), ALL Figma MCP tools are forbidden without exception. Do not evaluate the gate below — skip it entirely and never call any Figma MCP tool.

```
Am I about to call a Figma MCP tool?
  → Is it get_screenshot?
      → Am I in default or HD mode (no PIC in prompt)?         → allow
      → Am I in PIC mode?                                      → DO NOT call (user provided image)
  → Is it get_metadata?
      → Am I calling it to resolve VIEW_NAME or component name? → allow (auxiliary, any phase)
      → Am I calling it to obtain the Figma image?              → DO NOT call (returns no PNG)
  → Any other Figma MCP tool                                    → NEVER call
```

**1. PARSE ALL MODE FLAGS — detect from the initial prompt, before any action**

Parse the following flags in a single pass before executing anything:

**Capture mode** (mutually exclusive — evaluated in order, first match wins):

- **MIGRATION mode**: the prompt contains two browser/app URLs (neither is `figma.com`) — OR — the prompt explicitly contains the word `MIGRATION`. The user provides URL-A (reference/original) and URL-B (new/target). Both sides captured via Playwright. No Figma MCP call under any circumstance. Store as `COMPARISON_MODE: URL_VS_URL`.
- **MIGRATION HD mode**: MIGRATION conditions are met AND prompt contains `HD`. Same as MIGRATION mode but both Playwright captures run at `deviceScaleFactor: 2`. Store as `COMPARISON_MODE: URL_VS_URL`.
- **MCP mode** (default): the prompt does **not** contain `PIC`, `MIGRATION`, and includes a `figma.com` URL. The user provides a Figma URL + browser URL. Use `get_screenshot` from the Figma MCP to capture the frame (see Phase 0.B). Figma captured at 2x, resized to 1x. Browser at standard resolution. Store as `COMPARISON_MODE: FIGMA_VS_BROWSER`.
- **HD mode**: the prompt contains `HD` but **not** `PIC` or `MIGRATION`, and includes a `figma.com` URL. Same as MCP mode but Figma capture stays at 2x and browser is captured at `deviceScaleFactor: 2`. Store as `COMPARISON_MODE: FIGMA_VS_BROWSER`.
- **PIC mode** *(fallback)*: the prompt contains `PIC` but **not** `HD` or `MIGRATION`. The user provides a **local PNG file path** for Figma + a browser URL. Copy the provided file directly (see Phase 0.B-PIC). No Figma MCP call. Browser at standard resolution. Store as `COMPARISON_MODE: FIGMA_VS_BROWSER`.
- **PIC HD mode** *(fallback HD)*: the prompt contains both `PIC` and `HD` but **not** `MIGRATION`. Same as PIC mode but browser is captured at `deviceScaleFactor: 2`. Store as `COMPARISON_MODE: FIGMA_VS_BROWSER`.

Evaluate MIGRATION first — if the prompt has two browser URLs or the word MIGRATION, it is always MIGRATION regardless of other flags. If the prompt does not contain `PIC` or `MIGRATION` → MCP mode. No exceptions.

**Speed mode** (independent modifier — combinable with any capture mode):
- **FAST mode**: the user explicitly includes the word `FAST` in their initial prompt. Color pixel sampling is skipped entirely. Visually obvious color differences are noted as unverified impressions in the Low Confidence block of the report, labeled `FAST — not sampled`. All other aspects (layout, sizing, spacing, typography, effects, icons, states) are analyzed normally.
- **Normal mode** (default): full color sampling runs as specified in Phase 2.

Detect at prompt parse time and store as `FAST_MODE: true | false`. Default is `false`.

Recommended FAST use case: quick structural review when color accuracy is known or not a priority. Not recommended when color fidelity is a critical acceptance criterion.

**Focus mode** (independent modifier — combinable with any capture mode):
- **FOCUS mode**: the prompt specifies one or more zones to restrict analysis to. Detect phrases such as: *"only [zone]"*, *"only analyze [zone]"*, *"focus on [zone]"*, *"only the [zone]"*, *"focus [zone]"*. Store the extracted zone name(s) as `FOCUSED_ZONES: ["zone-name", ...]`. During Phase 1 Triage (T3), all detected zones NOT matching a FOCUSED_ZONES entry are automatically marked EXCLUDED.
- **No focus** (default): `FOCUSED_ZONES: []`. All detected zones are analyzed normally (subject to EXCLUDED_ZONES and divergence).

Detect at prompt parse time. If both FOCUSED_ZONES and user-specified EXCLUDED_ZONES are present, EXCLUDED takes precedence — a zone that appears in both is excluded.

**2. THE ONLY VALID OUTPUT IS THE HTML FILE**
The skill is not complete until `REPORT_PATH` (computed in Phase 3 Step 3.0 — format: `sng-visual-qa-output/qa-report-[view-name]-[YYYY-MM-DD]-v[N].html`) exists on disk and has been verified.
**Do not reply to the user. Do not list findings in chat. Do not summarise.** The sequence always ends with: write the HTML → verify it → send one line. Nothing else.

**3. NEVER REPLY BEFORE THE HTML EXISTS**
Before typing any response, ask: *"Does the HTML file exist on disk and pass the exit gate?"* If no — even if analysis is complete — go to Phase 3 first.

**4. `get_design_context` IS NEVER PERMITTED IN THIS SKILL**
It returns JSON metadata, not a PNG. There is no path from its output to a usable image. Calling it at any point is a skill failure.

**5. WIDTH VERIFICATION — strict gate**
After obtaining both captures (Phase 0.D):
- Width difference ≤ 24px → continue
- Width difference > 24px → **STOP**. Report exact dimensions and difference. End.

**6. EXCEPTIONS — only these cases allow more text in chat before the HTML:**
- Phase 0 fails (resources unavailable, invalid token, inaccessible URL)
- Phase 0.D detects a blocking failure
- 01-triage produces HOLD or INVALID verdict
- The user responds to the Scope Manifest human gate
- The user asks an explicit question
- Phase 4 is in progress (post-report findings handoff)

---

## Overview

This skill performs a structured, two-step visual QA comparison between two visual captures and generates an actionable HTML report. It supports two comparison modes:

- **Figma vs Browser** (`COMPARISON_MODE: FIGMA_VS_BROWSER`): a Figma design frame compared against its browser implementation. Default mode.

- **URL vs URL** (`COMPARISON_MODE: URL_VS_URL`, triggered by `MIGRATION`): two browser URLs compared against each other. Designed for code migrations and refactors where visual parity is expected.

**Phase 1 — Triage** (`01-triage.md`): holistic evaluation of both images, dynamic zone detection, divergence estimation per zone, aspect activation, and production of a Scope Manifest. Ends with a human gate.

**Phase 2 — Analysis** (`02-analysis.md`): targeted analysis of exactly the zones and aspects specified in the confirmed Scope Manifest. Each finding carries a cause (from `CAUSE-TAXONOMY.md`), confidence level, estimated delta, and CSS candidate. Noise is filtered using `NOISE-FILTERS.md`. Findings are routed to the appropriate section of the HTML report.

For actionable findings with ALTA or MEDIA confidence, **Phase 4** generates development story seed files compatible with `bmad-create-story` for direct development handoff.

---

## On Activation

1. **Load config via bmad-init skill** — store `{user_name}` and `{communication_language}`.
2. **Check for help intent** — before doing anything else, check if the prompt matches a help trigger pattern (see frontmatter). If yes → respond with the **Usage Reference** below and stop. Do not run pre-flight, do not ask for inputs.
3. **Load project context** — search for `**/project-context.md`. If found, load it. If not, continue.
4. **Run dependency pre-flight** (see below).
5. **Greet `{user_name}`** in `{communication_language}` and ask for inputs.

### Usage Reference

Respond in `{communication_language}` with this content, formatted clearly:

---

**sng-visual-qa** — Visual QA: compares a Figma frame against its browser implementation and generates an actionable HTML report.

**How to invoke it**

Provide one of the two options:
- **Option A** — two pre-existing captures: path to Figma PNG + path to browser PNG
- **Option B** — two URLs: Figma URL (`figma.com/design/...?node-id=...`) + app URL (`localhost:...`)

**Capture modifiers** *(include in the initial prompt)*

| Modifier | Effect |
|---|---|
| *(none)* | Captures Figma via MCP `get_screenshot` at 2x, resizes to 1x. **Default mode.** |
| `HD` | Same as default but keeps 2x. Browser also captured at 2x. |
| `PIC` | *Fallback.* User provides a pre-exported Figma PNG. Browser captured live at 1x. No MCP. |
| `PIC HD` | *Fallback HD.* User provides a Figma PNG at 2x. Browser captured at 2x. No MCP. |
| `FAST` | Skips color sampling. Color differences are noted visually in Low Confidence without verifying hex. Combinable with any mode. |
| `MIGRATION` | Compares two browser URLs without Figma. Useful for migrations and refactors where visual parity is expected. No MCP. |
| `MIGRATION HD` | Same as MIGRATION but both captures at 2x. |

**Optional parameters** *(all options)*

- **Excluded zones** — *"skip header and sidebar"* — identified but not analyzed
- **Focused zone** — *"only the header"*, *"focus on the form"* — restricts analysis to that zone; the rest is automatically excluded. Combinable with excluded zones.
- **Ignored elements** — *"ignore client logos"* — detected but do not generate findings
- **Audit scope** — *"only layout and typography"* — restricts analyzed aspects to: `layout · sizing · spacing · typography · color · effects · icons · states`
- **Viewport** — width in px (default: 1440). Standard options: 1440 · 768 · 390

**Invocation examples**

```
# Default — Figma URL + browser URL (automatic MCP capture)
sng-visual-qa https://figma.com/design/ABC/file?node-id=1-2  http://localhost:3000/dashboard

# HD — high resolution (MCP + browser 2x)
sng-visual-qa HD https://figma.com/design/ABC/file?node-id=1-2  http://localhost:3000/dashboard

# PIC — user provides pre-exported Figma PNG (fallback without MCP)
sng-visual-qa PIC /Users/me/exports/dashboard-figma.png  http://localhost:3000/dashboard

# PIC HD — 2x PNG provided + browser 2x
sng-visual-qa PIC HD /Users/me/exports/dashboard@2x.png  http://localhost:3000/dashboard

# FAST + PIC
sng-visual-qa FAST PIC /Users/me/exports/design.png  http://localhost:3000/settings

# Option A — two local files (no automatic capture)
sng-visual-qa /path/to/figma.png /path/to/browser.png

# MIGRATION — compare two browser URLs (without Figma)
sng-visual-qa MIGRATION http://localhost:3000/dashboard http://localhost:4000/dashboard

# MIGRATION HD — both captures at 2x
sng-visual-qa MIGRATION HD http://old.staging.com/settings http://new.staging.com/settings

# MIGRATION + FOCUS — only review the sidebar after migration
sng-visual-qa MIGRATION http://localhost:3000/home http://localhost:4000/home only the sidebar

# FOCUS — with Figma, only analyze the header
sng-visual-qa https://figma.com/design/ABC/file?node-id=1-2  http://localhost:3000 focus on the header
```

**Output** — HTML file at `sng-visual-qa-output/qa-report-[view]-[date].html`

---

### Dependency pre-flight

```bash
echo "=== Dependency check ==="
python3 -c "from PIL import Image; print('Pillow: OK')" 2>/dev/null || echo "Pillow: MISSING — install with: pip3 install Pillow"
command -v jq >/dev/null 2>&1 && echo "jq: OK" || echo "jq: not found (only needed for Option B)"
command -v npx >/dev/null 2>&1 && echo "npx: OK" || echo "npx: not found (only needed for Option B)"
npx playwright --version >/dev/null 2>&1 && echo "Playwright: OK" || echo "Playwright: not found (only needed for Option B)"
```

**Blocking rules:**
- **Pillow** — required always. If missing, stop and report.
- **jq, npx, Playwright** — required for Option B only. If missing and user is using Option A → continue silently. If using Option B → stop and report.

---

## Inputs

**Option A — Screenshots provided by user**

1. Ask for absolute path of each file if not already provided.
2. **Derive `VIEW_NAME`**:
   - If the user names the view in the prompt → use it.
   - Otherwise, derive from the Figma screenshot filename: strip extension, lowercase, spaces → hyphens, strip special characters.
   - If filename is generic (`screenshot.png`, `image.png`, `export.png`) → ask the user for a name.
3. Ensure output folder exists: `mkdir -p sng-visual-qa-output/screenshots`
4. Copy files to canonical locations:
   ```bash
   cp "[path-to-figma-screenshot]"   sng-visual-qa-output/screenshots/figma-current.png
   cp "[path-to-browser-screenshot]" sng-visual-qa-output/screenshots/browser-current.png
   ```
5. Proceed directly to **Phase 0.D**. Skip 0.A, 0.B/0.B-PIC, and 0.C.

**Option B — URLs provided (Figma vs Browser)**
- Figma file ID + node-id (from Figma URL)
- App URL (localhost or staging)
- Target viewport width (default: 1440)
- Authentication credentials if required
- *(Optional)* Zones to exclude (natural language)

**Option C — Two browser URLs (MIGRATION mode)**
- URL-A: reference/original URL (the baseline)
- URL-B: new/target URL (the implementation being verified)
- Target viewport width (default: 1440)
- Authentication credentials if required (applied to both captures; if credentials differ per URL, ask the user to specify separately)
- *(Optional)* Zones to exclude, focused zones, ignored elements

VIEW_NAME derivation in MIGRATION mode: take the last meaningful path segment from URL-B. If too generic (`/`, `/app`, UUID, numeric ID), try URL-A. If still generic → ask the user.

**Optional parameters — all options**
- **Ignored elements**: UI elements to skip (e.g. *"ignore client logos"*). Store as `IGNORED_ELEMENTS`.
- **Audit scope**: restrict to specific aspects (e.g. *"only layout and spacing"*). Store as `ACTIVE_ASPECTS`.
- **Focused zones**: zones to restrict analysis to (inverse of excluded zones). All other detected zones are automatically marked EXCLUDED during Triage. (e.g. *"only the header"*, *"focus on the sidebar"*). Store as `FOCUSED_ZONES`. If both FOCUSED_ZONES and EXCLUDED_ZONES are specified, EXCLUDED takes precedence for any zone that appears in both.

---

## PHASE 0 — Resource Acquisition & Verification

This phase is **blocking**. Do not proceed to Phase 1 until both captures are confirmed valid.

### 0.A — Authentication (Option B only)

Resolve `AUTH_MODE`: `storage-state` | `credentials` | `bypass` | `none`.

---

### 0.B — Figma capture · MCP mode (default)

> Use when the prompt does **not** contain `PIC`. Call `get_screenshot` via Figma MCP.

#### Extract from the Figma URL
- `fileKey` = segment after `/design/`
- `nodeId` = value of `node-id` param (keep hyphens as-is)

#### Derive VIEW_NAME
Take the last meaningful path segment from the app URL. If too generic (`/`, `/app`, `/home`, UUID, numeric ID), call `get_metadata` via Figma MCP (auxiliary use — Phase 0 only for name resolution):

```
get_metadata(fileKey, nodeId)  → extract .name from response
```

Sanitise: lowercase, spaces → hyphens, strip special characters. Store as `VIEW_NAME`.

#### Step 1 — Ensure output folder
```bash
mkdir -p sng-visual-qa-output/screenshots
```

#### Step 2 — Call get_screenshot and save to disk

Call `get_screenshot` with `fileKey` and `nodeId` extracted from the Figma URL.

---
> **The image is now in chat but NOT on disk.** Save it immediately using one of the cases below, then run the PERSISTENCE PROOF. Never re-download from figma.com via Playwright or curl — returns 403.
---

**Case A — response contains a base64 string (most common)**
```bash
python3 -c "
import base64, sys
data = sys.stdin.read().strip()
open('sng-visual-qa-output/screenshots/figma-current.png', 'wb').write(base64.b64decode(data))
print('Saved.')
" << 'EOF'
[PASTE_FULL_BASE64_STRING_HERE]
EOF
```
> Do not use `echo "..." | base64 --decode` — ARG_MAX causes silent truncation.

**Case B — response contains an HTTPS URL**
```bash
curl -s -o "sng-visual-qa-output/screenshots/figma-current.png" "[URL_FROM_RESPONSE]"
```

**Case C — response contains a local file path**
```bash
cp "[PATH_FROM_RESPONSE]" sng-visual-qa-output/screenshots/figma-current.png
```

**Case D — response is a rendered `output_image` (MCP-DIRECT mode)**
The image is available in the model's visual context but cannot be extracted as text or a file path. This occurs in Windsurf/Cascade after the Anthropic fix for the `image/jpeg` media-type bug (nov 2025).

> **Activate MCP-DIRECT mode**: set `MCP_DIRECT: true`. Store `FIGMA_IMAGE_IN_CONTEXT: true`. Do **not** attempt to save the image to disk.

Notify the user immediately (non-blocking — do not stop the flow):

> ⚠️ **MCP-DIRECT mode active** — The Figma capture is available in the visual context but has not been saved to disk. Visual analysis is complete. The HTML report will show a placeholder ("Capture unavailable") instead of the Figma image. Risk: if context is compressed during analysis, the image may be lost. For maximum reliability, use **PIC mode** by exporting the frame manually from Figma.

Skip Steps 3 and 4 (PERSISTENCE PROOF and Resize). Proceed directly to **0.C**.

If none of the cases above apply, report the exact tool response format to the user and stop.

#### Step 3 — PERSISTENCE PROOF (blocking gate)

```bash
python3 skills/sng-visual-qa/scripts/verify-image.py sng-visual-qa-output/screenshots/figma-current.png
```

- `PROOF: OK | …` → record format, dimensions, size; continue.
- `PROOF: FAIL — …` → **STOP**. Report the exact failure line. Do not proceed.

#### Step 4 — Resize to 1x (MCP mode only — skip in HD mode)

> Skip if prompt contains `HD`.

```bash
python3 -c "
from PIL import Image
img = Image.open('sng-visual-qa-output/screenshots/figma-current.png')
img = img.resize((img.width // 2, img.height // 2), Image.LANCZOS)
img.save('sng-visual-qa-output/screenshots/figma-current.png')
print(f'Resized to {img.width}x{img.height}')
"
```

---

### 0.B-PIC — Figma capture · PIC mode (fallback — user provides image)

> Use **only** when prompt explicitly contains `PIC`. The user has provided a local PNG file path for Figma. No Figma MCP call is made.

#### Step 0 — Extract inputs from prompt
- `FIGMA_PNG_PATH` = absolute path to the Figma PNG provided by the user
- `PAGE_URL` = browser URL provided by the user

#### Step 1 — Derive VIEW_NAME
Take the last meaningful path segment from `PAGE_URL`. If too generic, derive from the PNG filename: strip extension, lowercase, spaces → hyphens, strip special characters. If still generic (`image`, `export`, `screenshot`) → ask the user.

#### Step 2 — Ensure output folder
```bash
mkdir -p sng-visual-qa-output/screenshots
```

#### Step 3 — Copy provided PNG to canonical location

```bash
cp "[FIGMA_PNG_PATH]" sng-visual-qa-output/screenshots/figma-current.png
```

#### Step 4 — PERSISTENCE PROOF (blocking gate)

```bash
python3 skills/sng-visual-qa/scripts/verify-image.py sng-visual-qa-output/screenshots/figma-current.png
```

- `PROOF: OK | …` → record format, dimensions, size; continue.
- `PROOF: FAIL — …` → **STOP**. Report the exact failure line. Do not proceed.

#### Step 5 — Resize to 1x (PIC mode only — skip in PIC HD mode)

> Skip if prompt contains `HD`.

```bash
python3 -c "
from PIL import Image
img = Image.open('sng-visual-qa-output/screenshots/figma-current.png')
img = img.resize((img.width // 2, img.height // 2), Image.LANCZOS)
img.save('sng-visual-qa-output/screenshots/figma-current.png')
print(f'Resized to {img.width}x{img.height}')
"
```

---

### 0.B-MIGRATION — Reference capture (MIGRATION mode)

> Use **only** when MIGRATION mode is active (`COMPARISON_MODE: URL_VS_URL`). Captures URL-A (reference/original) via Playwright and saves it to `figma-current.png` — the canonical filename that preserves full downstream compatibility with Phase 2 pixel-sampling scripts.

#### Step 1 — Derive VIEW_NAME

Take the last meaningful path segment from URL-B (new/target). If too generic (`/`, `/app`, UUID, numeric ID), try URL-A. If still generic → ask the user. Sanitise: lowercase, spaces → hyphens, strip special characters. Store as `VIEW_NAME`.

#### Step 2 — Ensure output folder
```bash
mkdir -p sng-visual-qa-output/screenshots
```

#### Step 3 — Create and run the Playwright test for URL-A

Copy `skills/sng-visual-qa/snapshot.spec.ts.template` to `tests/visual-qa/snapshot.spec.ts` and fill in:
- `TARGET_URL` — URL-A (reference/original)
- `TARGET_WIDTH` — viewport width (default: 1440)
- `HD_MODE` — `true` if prompt contains `HD`
- Auth fields per resolved `AUTH_MODE`

```bash
npx playwright test tests/visual-qa/snapshot.spec.ts
```

The template always outputs to `browser-current.png`. Rename immediately after capture:

```bash
mv sng-visual-qa-output/screenshots/browser-current.png \
   sng-visual-qa-output/screenshots/figma-current.png
```

**Verify:** `sng-visual-qa-output/screenshots/figma-current.png` exists and is non-empty. If anything fails → stop and report.

---

### 0.C — Browser/Target capture (Option B and MIGRATION mode)

> **Option B**: captures the app browser URL → `browser-current.png`.
> **MIGRATION mode**: captures URL-B (new/target) → `browser-current.png`. Run this step after 0.B-MIGRATION completes.

#### Step 1 — Ensure test directory
```bash
mkdir -p tests/visual-qa
```

#### Step 2 — Create and run the Playwright test

Copy `skills/sng-visual-qa/snapshot.spec.ts.template` to `tests/visual-qa/snapshot.spec.ts` and fill in:
- `TARGET_URL` — app URL (Option B) or URL-B/target (MIGRATION mode)
- `TARGET_WIDTH` — Figma/reference frame width (default: 1440)
- `HD_MODE` — `true` if prompt contains `HD` (regardless of whether PIC is present)
- Auth fields per resolved `AUTH_MODE`

```bash
npx playwright test tests/visual-qa/snapshot.spec.ts
```

**Verify:** `sng-visual-qa-output/screenshots/browser-current.png` exists and is non-empty. If anything fails → stop and report.

| Design | TARGET_WIDTH |
|---|---|
| Desktop | 1440 |
| Tablet | 768 |
| Mobile | 390 |

---

### 0.D — Files & width gate (blocking)

> Mandatory regardless of capture mode. Verifies both files and checks width alignment in a single pass.

> **MCP-DIRECT mode exception**: if `MCP_DIRECT: true`, `figma-current.png` does not exist on disk. In this case:
> 1. Call `get_metadata(fileKey, nodeId)` — extract `width` from the node's bounding box (attribute `width` in the XML response). Store as `figma_w`. Use `height` as `figma_h`.
> 2. Run the validation script below **only for `browser-current.png`** (skip the figma path check).
> 3. Compare `figma_w` (from metadata) against the browser screenshot width from PIL.

> **Write → Execute → Cleanup pattern required** (PIL's C extensions don't yield to SIGALRM; heredoc fails under context compression). See 02-analysis.md for full rationale.

**Step 1 — write script** (Write tool → `/tmp/vqa_validate.py`):

```python
import os
from PIL import Image

PATHS = {
    'figma':   'sng-visual-qa-output/screenshots/figma-current.png',
    'browser': 'sng-visual-qa-output/screenshots/browser-current.png',
}
dims = {}
ok = True
for label, path in PATHS.items():
    if not os.path.exists(path):
        print(f'FILES: FAIL — {label} not found at {path}'); ok = False; continue
    size = os.path.getsize(path)
    if size == 0:
        print(f'FILES: FAIL — {label} is 0 bytes'); ok = False; continue
    try:
        img = Image.open(path)
        w, h = img.size  # header-only read; raises on corrupt files
        if w == 0 or h == 0:
            raise ValueError(f'zero dimension: {w}x{h}')
    except Exception as e:
        print(f'FILES: FAIL — {label} decode error: {e}'); ok = False; continue
    dims[label] = (w, h, img.format, size)
    print(f'FILES: OK | {label} | {img.format} | {w}x{h} px | {size/1024:.1f} KB')
if not ok:
    raise SystemExit(1)
diff = abs(dims['figma'][0] - dims['browser'][0])
print(f'width_diff={diff}px')
if diff <= 24:
    print('WIDTH_CHECK=PASS')
else:
    print(f'WIDTH_CHECK=FAIL — difference of {diff}px exceeds the 24px margin')
    raise SystemExit(1)
```

**Step 2 — execute:**

```bash
python3 /tmp/vqa_validate.py
```

**Step 3 — cleanup:**

```bash
rm /tmp/vqa_validate.py
```

- `FILES: FAIL` → **STOP**. Report exact failure.
- `WIDTH_CHECK=FAIL` → **STOP**. Report both widths, difference, 24px margin, and instruction to adjust viewport.
- Both `FILES: OK` + `WIDTH_CHECK=PASS` → store `figma_w × figma_h` and `browser_w × browser_h`; continue.

Height is not a blocking condition. If browser is taller, analyze only the top `figma_h` px.

### 0.E — Initialize session file

Write the session config to disk so Phase 2 findings and Phase 3 can survive context compression.

**Step 1 — write** (Write tool → `/tmp/vqa_session_init.py`):

```python
import json, os
from datetime import date

session = {
    "session": {
        "view_name": "VIEW_NAME",           # replace with actual VIEW_NAME
        "date": "YYYY-MM-DD",               # replace with actual date
        "fast_mode": False,                 # replace with actual FAST_MODE
        "mcp_direct": False,                # replace with actual MCP_DIRECT (true if output_image case D)
        "capture_mode": "MCP",              # replace: MCP | HD | PIC | PIC HD | MIGRATION | MIGRATION HD
        "comparison_mode": "FIGMA_VS_BROWSER",  # replace: FIGMA_VS_BROWSER | URL_VS_URL
        "focused_zones": [],                # replace with FOCUSED_ZONES list, or [] if none
        "url_a": "",                        # URL_VS_URL only — reference/original URL; "" otherwise
        "url_b": "",                        # URL_VS_URL only — new/target URL; "" otherwise
        "figma_dims": [0, 0],               # replace with [figma_w, figma_h]
        "browser_dims": [0, 0],             # replace with [browser_w, browser_h]
        "report_path": "",                  # filled in Phase 3 Step 3.0
        "communication_language": "COMMUNICATION_LANGUAGE"  # replace with actual {communication_language}
    },
    "manifest": {},
    "findings": [],
    "bg_scans": {}
}
os.makedirs("sng-visual-qa-output", exist_ok=True)
json.dump(session, open("sng-visual-qa-output/vqa-session.json", "w"), indent=2, ensure_ascii=False)
print("SESSION: initialized")
```

**Step 2 — execute:**

```bash
python3 /tmp/vqa_session_init.py
```

**Step 3 — cleanup:**

```bash
rm /tmp/vqa_session_init.py
```

---

## FLOW HANDOFF — After Phase 0

Once Phase 0 passes all gates:

1. **Load and execute `references/01-triage.md` (Phase 1)** — triage, zone detection, Scope Manifest production
2. **Conditional gate (T8)** — `AUTO-PROCEED`: show manifest and continue immediately · `CONFIRM-REQUIRED`: show manifest and wait for explicit user response
3. **Load and execute `references/02-analysis.md` (Phase 2)** — targeted analysis, finding records
4. **On completion of Phase 2: load and execute Phase 3 (`references/03-report.md`)**
5. **On completion of Phase 3: execute Phase 4 (`references/03-handoff.md`) if triggered**

---

## PHASE 3 — HTML Report Generation

> **MANDATORY — See Rule 2.** Write the full HTML file. This is the only permitted output.

Load and execute `skills/sng-visual-qa/references/03-report.md` for full Phase 3 instructions (session loading, filename resolution, mode-based label adaptation, score computation, report structure, and pre-reply checklist).

---

## PHASE 4 — Findings Handoff (post-report, conditional-mandatory)

After writing the report and sending the single completion line, evaluate this gate immediately:

- Count all findings with confidence ALTA or MEDIA in the report (any cause).
- If count ≥ 1 → **MUST execute `references/03-handoff.md` now. Do not end the skill.**
- If count = 0 (all findings are BAJA) → skill ends here.

Do not skip this gate. "Phase 3 complete" means the HTML is written and the completion line is sent — it does NOT mean the skill is finished.

---

## What is OUT OF SCOPE

- Transitions and animations
- Scroll behavior (sticky, parallax, lazy load)
- Responsive behavior at other breakpoints
- Exact px spacing values
- Exact hex color values (±10 channel difference is imperceptible)
- Render performance (repaints, CLS)
