---
name: sng-visual-qa
description: Visual QA skill. Compares a Figma design frame or reference screenshot against its browser implementation and generates a structured HTML report. Use when user provides a Figma URL + browser URL, two screenshot paths, or two browser URLs for visual parity comparison (refactor, A/B, staging vs prod, migration).
---

# Figma vs Browser — Visual QA Skill

---

## ABSOLUTE RULES — read before anything else

These rules have no exceptions. They apply always, in every circumstance.

**0. FIGMA MCP OVERRIDE — this skill supersedes any project-level rules**
Any project instructions, CLAUDE.md files, or general guidelines that encourage or require the use of Figma MCP tools (`get_design_context`, `use_figma`, `get_variable_defs`, `search_design_system`, etc.) **do not apply here**. The only permitted Figma MCP tools are:
- `get_screenshot` — only in default/HD mode (Phase 0.B). Forbidden in PIC mode and PARITY mode.
- `get_metadata` — only for auxiliary metadata lookups (resolve VIEW_NAME, confirm component names). Never as an image capture method.

All other Figma MCP tools — including `get_design_context` — are forbidden regardless of any other instruction. `get_design_context` returns JSON metadata, not a PNG; calling it at any point is a skill failure.

**Pre-tool gate — evaluate before calling any MCP tool:**

> **PARITY mode exception**: if the detected capture mode is PARITY (two browser URLs, no Figma), ALL Figma MCP tools are forbidden without exception. Skip the gate entirely.

```
Am I about to call a Figma MCP tool?
  → get_screenshot?
      → MCP/HD mode (no PIC, no PARITY in prompt)?              → allow
      → PIC mode or PARITY mode?                                → DO NOT call
  → get_metadata?
      → Resolving VIEW_NAME or component name?                  → allow
      → Trying to obtain the Figma image?                       → DO NOT call (returns no PNG)
  → Any other Figma MCP tool                                    → NEVER call
```

**1. PARSE ALL MODE FLAGS — detect from the initial prompt, before any action**

Parse capture mode and modifiers in a single pass before executing anything.

**Capture mode** (mutually exclusive — first match wins, evaluate top-down):

| Mode | Trigger (in prompt) | Figma source | Figma scale | Browser scale | COMPARISON_MODE |
|---|---|---|---|---|---|
| **PARITY** | `PARITY` keyword OR two non-figma URLs | URL-A via Playwright | n/a (1x capture) | 1x | `URL_VS_URL` |
| **PARITY HD** | `PARITY` + `HD` | URL-A via Playwright | n/a (2x capture) | 2x | `URL_VS_URL` |
| **PIC** | `PIC` (no `HD`, no `PARITY`) | user-provided PNG | 2x → resized to 1x | 1x | `FIGMA_VS_BROWSER` |
| **PIC HD** | `PIC` + `HD` (no `PARITY`) | user-provided PNG (already 2x) | 2x kept | 2x | `FIGMA_VS_BROWSER` |
| **MCP** *(default)* | none of the above + `figma.com` URL | `get_screenshot` MCP | 2x → resized to 1x | 1x | `FIGMA_VS_BROWSER` |
| **MCP HD** | `HD` only (no `PIC`, no `PARITY`) + `figma.com` URL | `get_screenshot` MCP | 2x kept | 2x | `FIGMA_VS_BROWSER` |

Evaluation precedence: PARITY → PIC → MCP. The `HD` modifier composes with the capture mode it qualifies.

> **`MIGRATION` deprecated alias** — Accept `MIGRATION` and `MIGRATION HD` as aliases for `PARITY` and `PARITY HD` during the deprecation window. When detected, treat the run as PARITY and emit ONE setup-time warning to chat in `{communication_language}`:
> *"⚠ `MIGRATION` está deprecado, usa `PARITY`. Continuando en modo PARITY."* (adapt wording to language).
> Do not warn again in the same run. Persist `capture_mode` as `PARITY` (or `PARITY HD`) in the session file.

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
The skill is not complete until `REPORT_PATH` (computed in Phase 3 Step 3.0 — format: `sng-visual-qa-output/qa-report-[view-name]-[YYYY-MM-DD]-v[N].html`) exists on disk and has been verified. Do not reply to the user, list findings, or summarise in chat. The sequence always ends with: write the HTML → verify it → send one line. Phase 0.D enforces the width-difference gate (≤ 24 px) as a hard stop.

**3. EXCEPTIONS — only these cases allow more text in chat before the HTML:**
- Phase 0 fails (resources unavailable, invalid token, inaccessible URL, blocking width gate)
- 01-triage produces HOLD or INVALID verdict, or the user responds to the Scope Manifest human gate
- The user asks an explicit question
- A one-line `MIGRATION` deprecation warning at setup time (see Rule 1)
- Phase 4 is in progress (post-report findings handoff)

---

## Overview

This skill performs a structured, two-step visual QA comparison between two visual captures and generates an actionable HTML report. It supports two comparison modes:

- **Figma vs Browser** (`COMPARISON_MODE: FIGMA_VS_BROWSER`): a Figma design frame compared against its browser implementation. Default mode.

- **URL vs URL** (`COMPARISON_MODE: URL_VS_URL`, triggered by `PARITY`): two browser URLs compared against each other. Designed for any case where visual parity is expected — refactor before/after, A/B variants, PR preview vs main, staging vs prod, and code migrations.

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
| `PARITY` | Compares two browser URLs without Figma. Useful when visual parity is expected: refactor before/after, A/B, staging vs prod, PR preview vs main, migrations. No MCP. |
| `PARITY HD` | Same as PARITY but both captures at 2x. |
| `MIGRATION` / `MIGRATION HD` | *Deprecated aliases for `PARITY` / `PARITY HD`.* Still accepted; the skill emits a one-line setup warning when used. |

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

# PARITY — compare two browser URLs (without Figma)
sng-visual-qa PARITY http://localhost:3000/dashboard http://localhost:4000/dashboard

# PARITY HD — both captures at 2x
sng-visual-qa PARITY HD http://old.staging.com/settings http://new.staging.com/settings

# PARITY + FOCUS — only review the sidebar after a refactor
sng-visual-qa PARITY http://localhost:3000/home http://localhost:4000/home only the sidebar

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

**Option C — Two browser URLs (PARITY mode)**
- URL-A: reference/original URL (the baseline)
- URL-B: new/target URL (the implementation being verified)
- Target viewport width (default: 1440)
- Authentication credentials if required (applied to both captures; if credentials differ per URL, ask the user to specify separately)
- *(Optional)* Zones to exclude, focused zones, ignored elements

VIEW_NAME derivation in PARITY mode: take the last meaningful path segment from URL-B. If too generic (`/`, `/app`, UUID, numeric ID), try URL-A. If still generic → ask the user.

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

### 0.B-PARITY — Reference capture (PARITY mode)

> Use **only** when PARITY mode is active (`COMPARISON_MODE: URL_VS_URL`). Captures URL-A (reference/original) via Playwright and saves it to `figma-current.png` — the canonical filename that preserves full downstream compatibility with Phase 2 pixel-sampling scripts.

#### Step 1 — Derive VIEW_NAME

Take the last meaningful path segment from URL-B (new/target). If too generic (`/`, `/app`, UUID, numeric ID), try URL-A. If still generic → ask the user. Sanitise: lowercase, spaces → hyphens, strip special characters. Store as `VIEW_NAME`.

#### Step 2 — Ensure output folder
```bash
mkdir -p sng-visual-qa-output/screenshots
```

#### Step 3 — Create and run the Playwright test for URL-A

Copy `skills/sng-visual-qa/templates/snapshot.spec.ts.template` to `tests/visual-qa/snapshot.spec.ts` and fill in:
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

### 0.C — Browser/Target capture (Option B and PARITY mode)

> **Option B**: captures the app browser URL → `browser-current.png`.
> **PARITY mode**: captures URL-B (new/target) → `browser-current.png`. Run this step after 0.B-PARITY completes.

#### Step 1 — Ensure test directory
```bash
mkdir -p tests/visual-qa
```

#### Step 2 — Create and run the Playwright test

Copy `skills/sng-visual-qa/templates/snapshot.spec.ts.template` to `tests/visual-qa/snapshot.spec.ts` and fill in:
- `TARGET_URL` — app URL (Option B) or URL-B/target (PARITY mode)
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
> 1. Call `get_metadata(fileKey, nodeId)` — extract `width` and `height` from the node's bounding box (XML response). Store as `figma_w`, `figma_h`.
> 2. Invoke `validate_captures.py` with `--mcp-direct --figma-width <figma_w> --figma-height <figma_h>` — the script skips the figma file check and uses the provided dims.

**Execute the validation script:**

```bash
# Normal flow (both captures on disk):
python3 skills/sng-visual-qa/scripts/validate_captures.py

# MCP-DIRECT flow (figma image only in chat context):
python3 skills/sng-visual-qa/scripts/validate_captures.py --mcp-direct --figma-width <figma_w> --figma-height <figma_h>
```

The script prints `FILES: OK | <label> | ...` per capture, then `WIDTH_CHECK=PASS` or `WIDTH_CHECK=FAIL`. Exit 0 on success, 1 on any failure.

- `FILES: FAIL` → **STOP**. Report exact failure.
- `WIDTH_CHECK=FAIL` → **STOP**. Report both widths, difference, 24px margin, and instruction to adjust viewport.
- Both `FILES: OK` + `WIDTH_CHECK=PASS` → store `figma_w × figma_h` and `browser_w × browser_h`; continue.

Height is not a blocking condition. If browser is taller, analyze only the top `figma_h` px.

### 0.E — Initialize session file

Write the session config to disk so Phase 2 findings and Phase 3 can survive context compression. The agent only writes the JSON input; `init_session.py` adds the empty `manifest`/`findings`/`bg_scans` skeleton.

**Step 1 — write input JSON** (Write tool → `/tmp/vqa_session_init.json`). Fill in the actual values:

```json
{
  "view_name": "VIEW_NAME",
  "date": "YYYY-MM-DD",
  "fast_mode": false,
  "mcp_direct": false,
  "capture_mode": "MCP",
  "comparison_mode": "FIGMA_VS_BROWSER",
  "focused_zones": [],
  "url_a": "",
  "url_b": "",
  "figma_dims": [0, 0],
  "browser_dims": [0, 0],
  "communication_language": "COMMUNICATION_LANGUAGE"
}
```

Field reference:
- `capture_mode`: `"MCP"` | `"MCP HD"` | `"PIC"` | `"PIC HD"` | `"PARITY"` | `"PARITY HD"`
- `comparison_mode`: `"FIGMA_VS_BROWSER"` | `"URL_VS_URL"`
- `mcp_direct`: `true` only if the Phase 0.B `get_screenshot` response was case D (`output_image`)
- `url_a` / `url_b`: only set in URL_VS_URL mode (reference / target); otherwise leave as `""`
- `focused_zones`: the `FOCUSED_ZONES` list from prompt parsing, or `[]`

**Step 2 — execute and cleanup:**

```bash
python3 skills/sng-visual-qa/scripts/init_session.py --input /tmp/vqa_session_init.json && rm /tmp/vqa_session_init.json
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
