# sng-visual-qa

## General Description

**sng-visual-qa** is a structured visual QA skill that compares a design reference with its implementation and generates an actionable HTML report and handoff for the agent. The skill does not duplicate the DOM/CSS inspection that agents already performed. Its unique value is the visual inspection that they skip precisely because they "don't see."

It can work in two main modes:
- **Figma vs Browser**: Figma node vs real view in browser.
- **URL vs URL** (`PARITY`): two browser URLs without Figma, for any case where visual parity is expected — refactor before/after, A/B, staging vs prod, PR preview vs main, migrations.

The phased analysis is internally organized into 5 phases to overcome the typical "vague" evaluations of LLMs and produce findings with technical context (zone, severity, cause, and suggested action):
1. **Capture/validation** — same view/component, size and scale
2. **Triage + Scope Manifest** — with human gate
3. **Directed analysis** — by zones/aspects (layout, spacing, typography, color, icons, states, etc.)
4. **Single HTML report** — with cause classification (IMPL_ERROR, DATA_MISMATCH, BROWSER_LIMIT, UNKNOWN, etc.) and score weighted by zone priority
5. **Optional handoff** — to bmad-create-story

> **Recommended models**: Claude 4.6/4.7 Opus, which dominate visual reasoning. Performs better with reasoning models and high multimodal capacity. Avoid lite models or models with low reasoning effort.
> **Note**: This skill is in testing phase: it may report false positives due to model hallucinations.

---

## Workflow

The skill workflow follows this process:

### Phase 0: Capture and Validation
- Detect capture mode (MCP, HD, PIC, PARITY, etc.)
- Capture reference images (Figma or URL-A) and target (Browser or URL-B)
- Validate existing files and width alignment (maximum 24px difference)
- Initialize session file for persistence

### Phase 1: Triage (references/01-triage.md)
- Holistic evaluation of both images
- Dynamic zone detection
- Divergence estimation per zone
- Activation of aspects to analyze
- Production of Scope Manifest with human gate

### Phase 2: Analysis (references/02-analysis.md)
- Directed analysis of zones and aspects specified in the confirmed Scope Manifest
- Each finding includes: cause (from CAUSE-TAXONOMY.md), confidence level, estimated delta, CSS candidate
- Noise filtering using NOISE-FILTERS.md
- Routing findings to the appropriate section of the HTML report

### Phase 3: HTML Report Generation
- Calculation of global scores weighted by zone priority
- Generation of self-contained HTML report
- Classification of findings by severity and cause
- Insights and actionable recommendations

### Phase 4: Handoff (references/03-handoff.md)
- For findings with HIGH or MEDIUM confidence, generates development story seed files
- Compatible with bmad-create-story for direct handoff to development

---

## Modes

### Capture Modes

**MCP mode (default)**
- User provides Figma URL + browser URL
- Captures Figma via MCP `get_screenshot` at 2x, resizes to 1x
- Browser captured at standard resolution

**HD mode**
- Same as MCP but Figma maintains 2x and browser captured at `deviceScaleFactor: 2`
- Ideal for high-precision verifications
- Use with caution: involves higher token consumption

**PIC mode (fallback)**
- User provides a manually exported Figma PNG + browser URL
- Copies the provided file directly
- Browser captured live at 1x
- No Figma MCP

**PIC HD mode**
- User provides Figma PNG at 2x + browser URL
- Browser captured at 2x
- No Figma MCP
- Use with caution: involves higher token consumption

**PARITY mode**
- Compares two browser URLs without Figma
- Useful when visual parity is expected: refactor before/after, A/B, staging vs prod, PR preview vs main, migrations
- URL-A (reference/original) and URL-B (new/target)
- Both captures via Playwright
- No Figma MCP

**PARITY HD mode**
- Same as PARITY but both captures at 2x

> `MIGRATION` and `MIGRATION HD` are still accepted as deprecated aliases of `PARITY` / `PARITY HD`. The skill emits a one-line setup warning when used.

### Additional Modifiers

**FAST mode**
- Skips color sampling
- Color differences are noted visually at Low Confidence without verifying hex
- All other aspects (layout, sizing, spacing, typography, effects, icons, states) are analyzed normally
- Combinable with any capture mode

**FOCUS mode**
- Restricts analysis to a specific zone
- Detects phrases like "solo el [zone]", "focus en [zone]", "only [zone]"
- Other zones are automatically excluded
- Combinable with zones to exclude

---

## Optional Parameters

- **Zones to exclude** — e.g. "omit header and sidebar" — identified but not analyzed. Important to reduce execution time and tokens.

- **Focal zone** — "solo el header", "focus en el form" — restricts analysis to that zone; the rest are automatically excluded. Combinable with zones to exclude.

- **Elements to ignore** — "ignorar logos de cliente" — detected but do not generate findings.

- **Audit scope** — "solo layout y tipografía" — restricts analyzed aspects to: layout · sizing · spacing · typography · color · effects · icons · states

- **Viewport** — width in px (default: 1440). Standard options: 1440 · 768 · 390

---

## Outputs

### HTML Report
Self-contained file at `sng-visual-qa-output/qa-report-[view-name]-[YYYY-MM-DD]-v[N].html` that includes:

- **Side-by-side comparison** — reference and target images
- **Global score** — weighted by zone priority (0-100)
- **Main findings** — classified by severity (CRITICAL, NOTABLE, MINOR)
- **Browser limitations** — differences explained by rendering limitations
- **Low Confidence** — findings requiring DevTools inspection
- **Insights** — actionable summary with specific recommendations

### Session Files
`sng-visual-qa-output/vqa-session.json` — persists configuration and findings between phases

### Development Handoff (optional)
Story seed files compatible with `bmad-create-story` for findings with HIGH or MEDIUM confidence

---

## Use Cases

- Validate if an implemented screen respects its Figma design
- Visual QA before release on critical views (dashboard, tables, forms)
- Detect visual regressions after CSS/component changes
- Compare visual parity between two apps during migrations that must maintain look&feel

---

## When to Invoke

- After dev agent or review task
- Can be invoked manually or customize agents to incorporate it autonomously in the workflow
- In this case, the HTML output can be omitted

---

## Considerations

- Full view analyses can take several minutes, so it's preferable to run the skill indicating specific analysis zones or omitting zones that are not relevant
- Figma MCP returns output_image to the agent conversation, not as an image file, so the image lives only in context; the HTML output will not include it

---

## Usage Examples

```
# 1) Standard Figma vs browser comparison
sng-visual-qa https://figma.com/design/ABC/file?node-id=1-2 http://localhost:3000/dashboard

# 2) High definition (figma @2x and localhost capture on retina screen)
sng-visual-qa HD https://figma.com/design/ABC/file?node-id=1-2 http://localhost:3000/dashboard

# 3) Fallback with manually exported Figma PNG
sng-visual-qa PIC /Users/me/exports/dashboard-figma.png http://localhost:3000/dashboard

# 4) Focused review on a single zone
sng-visual-qa https://figma.com/design/ABC/file?node-id=1-2 http://localhost:3000 focus en el header

# 5) Review omitting zones
sng-visual-qa https://figma.com/design/ABC/file?node-id=1-2 http://localhost:3000 omite header y navegación principal

# 6) Parity — compare two browser URLs (refactor, A/B, staging vs prod, migration)
sng-visual-qa PARITY http://localhost:3000/dashboard http://localhost:4000/dashboard

# 7) FAST mode — fast structural review without color sampling
sng-visual-qa FAST https://figma.com/design/ABC/file?node-id=1-2 http://localhost:3000/settings

# 8) Two local files (without automatic capture)
sng-visual-qa /ruta/figma.png /ruta/browser.png
```

---

