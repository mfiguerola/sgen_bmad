# Phase 3 — HTML Report Generation

> **Config:** Communicate with user in `{communication_language}`.

**You are executing Phase 3 of the sng-visual-qa skill.**

Session is loaded and all findings are recorded. Your sole objective is to compute scores, write the self-contained HTML report, and pass the pre-reply checklist before sending any output to the user.

> **MANDATORY — See Rule 2 in SKILL.md.** Write the full HTML file first. This is the only permitted output.

---

### Step 3.0 — Load session + resolve output filename

**Load session file** (Write tool → `/tmp/vqa_load_session.py`):

```python
import json, os
path = "sng-visual-qa-output/vqa-session.json"
if os.path.exists(path):
    s = json.load(open(path))
    print(f"SESSION LOADED: {len(s.get('findings', []))} findings  view={s['session']['view_name']}")
else:
    print("SESSION NOT FOUND — using conversational state")
```

Execute and cleanup:

```bash
python3 /tmp/vqa_load_session.py && rm /tmp/vqa_load_session.py
```

If `SESSION LOADED` → use `findings[]` array from the JSON to build the report.  
If `SESSION NOT FOUND` → continue with findings from conversational state (fallback).

**Resolve output filename** — compute the next available version number for this view and date:

```bash
python3 - << 'PYEOF'
import os

view = "VIEW_NAME"        # replace with actual VIEW_NAME
date = "YYYY-MM-DD"       # replace with actual date
base = f"sng-visual-qa-output/qa-report-{view}-{date}"
ext  = ".html"
v = 1
while os.path.exists(f"{base}-v{v}{ext}"):
    v += 1
print(f"{base}-v{v}{ext}")
PYEOF
```

Store the printed path as `REPORT_PATH`. Use it as the filename for all subsequent steps in this phase.

**Naming pattern:** `sng-visual-qa-output/qa-report-[VIEW_NAME]-[YYYY-MM-DD]-v[N].html`
- First run of the day → `-v1`
- Second run (same view, same day) → `-v2`, and so on
- The highest version number is always the most recent report

**Update session file** with `REPORT_PATH` (inline, single line — Write tool → `/tmp/vqa_set_report.py`):

```python
import json, os
path = "sng-visual-qa-output/vqa-session.json"
if os.path.exists(path):
    s = json.load(open(path))
    s["session"]["report_path"] = "REPORT_PATH"   # replace with actual REPORT_PATH
    json.dump(s, open(path, "w"), indent=2, ensure_ascii=False)
    print("SESSION: report_path updated")
```

Execute and cleanup: `python3 /tmp/vqa_set_report.py && rm /tmp/vqa_set_report.py`

Generate a single self-contained HTML file at `REPORT_PATH`.

### Step 3.0-M — Mode-based label adaptation

Read `comparison_mode` from the session file and apply the corresponding label set throughout the entire report HTML before writing it.

**If `comparison_mode = URL_VS_URL`:**
- Left side label: **"Reference"** (show URL-A in smaller text below the label)
- Right side label: **"New"** (show URL-B in smaller text below the label)
- Report main title: *"Visual QA — Migration URL vs URL"*
- Header badge (alongside date and viewport): *"Mode: Migration"*
- Replace every occurrence of the word *"Figma"* in section headings, finding cards, and score panels with *"Reference"*
- Replace every occurrence of the word *"Browser"* in section headings, finding cards, and score panels with *"New"*
- Insights must include a bullet: *"Migration comparison — findings represent visual regressions between the reference implementation (URL-A) and the new implementation (URL-B)"*

**If `comparison_mode = FIGMA_VS_BROWSER`:**
- Labels remain "Figma" and "Browser" as in the current template. No changes.

**If `focused_zones` is non-empty:**
- Add an inline note in the report header (same line as excluded zones, or below it if both are present): *"Analysis restricted to: [zone-name, zone-name]"*
- Do not create a separate section for this — it is a header annotation only.

**If `mcp_direct = true` (MCP-DIRECT mode):**
- In the side-by-side image comparison panel, replace the Figma `<img>` element with this placeholder:
  ```html
  <div style="width:100%;aspect-ratio:var(--figma-aspect,auto);min-height:200px;
              background:#f0f0f0;display:flex;align-items:center;justify-content:center;
              border-radius:4px;border:1px solid #ddd;">
    <span style="color:#aaa;font-size:13px;font-family:sans-serif;">Capture unavailable</span>
  </div>
  ```
- Add a subtle badge in the header: *"Figma: MCP-Direct (no file)"*
- All other report sections (findings, scores, insights) remain unaffected.

### Step 3.1 — Pre-compute scores and insights

Before writing the HTML, compute the following from the finding records produced in Phase 2.

**Global score (zone-priority-weighted)**

Each finding contributes `severity_pts × zone_priority_factor` to the deduction:

| Severity | Base points |
|---|---|
| CRÍTICO | 20 |
| NOTABLE | 8 |
| MENOR | 3 |

| Zone manifest priority | Factor |
|---|---|
| 1 (most divergent / most prominent) | × 1.5 |
| 2 | × 1.2 |
| 3 or higher | × 1.0 |
| zone not found in manifest | × 1.0 |

```
GLOBAL_SCORE = max(0, round(100 − Σ (severity_pts × priority_factor)))
```

Count only main findings (cause `IMPL_ERROR` or `DATA_MISMATCH`). BROWSER_LIMIT, DESIGN_AMBIGUITY, and UNKNOWN findings do not affect the score.

**Why priority-weighted**: a NOTABLE finding in a top-priority zone (hero, main content area) impacts user perception far more than the same finding in a peripheral zone (footer, breadcrumb). The Triage manifest already carries zone priorities — applying them to the score makes the headline number track perceived UX impact rather than raw count, and reduces score-rage caused by minor findings in low-priority zones.

Score level thresholds:
- ≥ 85 → class `high` / label "Alta"
- ≥ 60 → class `medium` / label "Media"
- ≥ 35 → class `low` / label "Baja"
- < 35 → class `broken` / label "Rota"

**Compute via script** (Write tool → `/tmp/vqa_score.py`):

```python
import json, os

PATH = "sng-visual-qa-output/vqa-session.json"
if not os.path.exists(PATH):
    print("SCORE: session not found — using fallback 100 / Alta")
    raise SystemExit(0)

session = json.load(open(PATH))

# Build zone-name → priority map from manifest. Strip sub-element suffix when matching.
zone_priority = {}
for z in session.get("manifest", {}).get("zones", []):
    name = (z.get("name") or "").strip()
    pri  = z.get("priority")
    if name and isinstance(pri, int):
        zone_priority[name] = pri

def factor(priority):
    if priority == 1: return 1.5
    if priority == 2: return 1.2
    return 1.0

SEV_PTS = {"CRÍTICO": 20, "CRITICO": 20, "NOTABLE": 8, "MENOR": 3}
COUNTABLE_CAUSES = {"IMPL_ERROR", "DATA_MISMATCH"}

raw_pts   = 0.0
counts    = {"CRÍTICO": 0, "NOTABLE": 0, "MENOR": 0}
breakdown = []

for f in session.get("findings", []):
    cause = (f.get("cause") or "").strip()
    if cause not in COUNTABLE_CAUSES:
        continue
    sev_raw = (f.get("severity") or "").strip()
    pts     = SEV_PTS.get(sev_raw)
    if pts is None:
        continue
    sev_key = "CRÍTICO" if sev_raw in ("CRÍTICO", "CRITICO") else sev_raw
    if sev_key in counts:
        counts[sev_key] += 1
    zone_full = (f.get("zone") or "").strip()
    zone_base = zone_full.split(">")[0].strip()
    pri       = zone_priority.get(zone_base)
    fac       = factor(pri)
    weighted  = pts * fac
    raw_pts  += weighted
    breakdown.append({
        "id":           f.get("id", "?"),
        "zone":         zone_base,
        "severity":     sev_key,
        "base_pts":     pts,
        "priority":     pri,
        "factor":       fac,
        "weighted_pts": round(weighted, 1),
    })

score = max(0, round(100 - raw_pts))
if   score >= 85: level, label = "high",   "Alta"
elif score >= 60: level, label = "medium", "Media"
elif score >= 35: level, label = "low",    "Baja"
else:             level, label = "broken", "Rota"

session["score"] = {
    "global":      score,
    "level":       level,
    "level_label": label,
    "counts":      counts,
    "raw_pts":     round(raw_pts, 1),
    "breakdown":   breakdown,
}
json.dump(session, open(PATH, "w"), indent=2, ensure_ascii=False)

print(f"GLOBAL_SCORE = {score}  ({label})  [class={level}]")
print(f"  Counts: CRÍTICO={counts['CRÍTICO']}  NOTABLE={counts['NOTABLE']}  MENOR={counts['MENOR']}")
print(f"  Raw weighted pts: {raw_pts:.1f}")
for b in breakdown:
    pri = b["priority"] if b["priority"] is not None else "—"
    print(f"  {b['id']:9s} zone={b['zone']:24s} {b['severity']:8s} {b['base_pts']:2d} × {b['factor']:.1f} = {b['weighted_pts']:5.1f}  (priority={pri})")
print("SESSION: score persisted")
```

Execute and cleanup: `python3 /tmp/vqa_score.py && rm /tmp/vqa_score.py`

Use the printed `GLOBAL_SCORE`, `level` (as `[SCORE_LEVEL_CLASS]` in the template), and `level_label` (as `[SCORE_LEVEL_LABEL]`) when writing the HTML.

**Per-aspect scores**

For each aspect activated (✓ or ⚠ in the Scope Manifest), assign one of:
- `ok` — 0 findings in this aspect
- `warn` — findings present but all MENOR severity, or all with cause DATA_MISMATCH / DESIGN_AMBIGUITY
- `fail` — any finding with severity CRÍTICO or NOTABLE and cause IMPL_ERROR

Only show activated aspects. Do not include ✗ aspects in the grid.

**Insights**

Write 3–5 bullets specific to this report. Rules:
- State the cause distribution plainly (e.g. "All findings are DATA_MISMATCH — no CSS implementation errors")
- Identify the zone with the highest finding density if there is one
- State the single most important action before the next review
- Note explicitly if there are no IMPL_ERROR findings (no handoff will be generated)
- No boilerplate ("analysis is complete", "see findings below", etc.)

---

The report must include:

1. **Header** — view name, date, viewport, finding counts by severity; excluded zones as a single inline note (not a separate section); if FOCUS mode active, add *"Analysis restricted to: [zones]"* note (see Step 3.0-M); active aspects if scoped; MIGRATION mode badge if `comparison_mode = URL_VS_URL`
2. **Score panel** — global score (number + level), per-aspect chips (ok/warn/fail), insights bullets
3. **Side-by-side image comparison** — both captures at the same visual scale, labeled per mode (Figma/Browser or Reference/New), with pixel dimensions; in URL_VS_URL mode, show URL-A and URL-B below each label
4. **Main findings by zone** — grouped by zone, ordered by manifest priority; each card shows: element, severity, aspect, cause, confidence, Figma/Browser diff, and one "Action" line (CSS candidate + fix for IMPL_ERROR; required action for DATA_MISMATCH; omit if no fix)
5. **Browser Limitations block** — only if BROWSER_LIMIT findings exist; explains they are not actionable
6. **Low Confidence block** — UNKNOWN and DESIGN_AMBIGUITY findings; labeled "requires DevTools" or "needs design spec"
7. **Ignored elements section** — only if `IGNORED_ELEMENTS` was specified

### Pre-Reply Checklist — all must pass before replying

1. `FILES: OK` for both captures + `WIDTH_CHECK=PASS` (Phase 0.D). **MCP-DIRECT exception**: if `mcp_direct = true`, only `browser-current.png` is checked via script; Figma dimensions come from `get_metadata`.
2. `REPORT_PATH` was computed in Step 3.0 and the file exists and is non-empty on disk
3. Image paths resolve correctly relative to the HTML file (`screenshots/figma-current.png`, `screenshots/browser-current.png`). **MCP-DIRECT exception**: if `mcp_direct = true`, `figma-current.png` does not exist — confirm the placeholder `<div>` is present in its place and the `browser-current.png` path resolves correctly.
4. No analysis, findings, or summaries sent in chat during this run
5. After sending the completion line, evaluate the Phase 4 gate (see PHASE 4 below).

Include `REPORT_PATH` in the single completion line sent to the user.

> **Language adaptation:** Replace all visible text labels in the template with equivalents in `{communication_language}`. Set `lang` attribute on `<html>` to the appropriate BCP 47 code.

See `skills/sng-visual-qa/report-template.html`.