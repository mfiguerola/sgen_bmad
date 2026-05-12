# Cause Taxonomy — sng-visual-qa

Every finding in Step 2 must carry one cause code from this taxonomy. The cause determines routing, severity weighting, and developer action.

---

## IMPL_ERROR

**Definition:** The implementation diverges from the design in a correctable way — CSS, component logic, or design token change.
**Confidence required:** ALTA or MEDIA. At confidence BAJA → reclassify as UNKNOWN.
**Developer action:** Fix required before handoff.
**Report section:** Main findings body.

---

## BROWSER_LIMIT

**Definition:** A known rendering limitation of the browser or OS that cannot be resolved with standard CSS. The implementation is doing the best possible given platform constraints.
**Examples:** Squircle corners, sub-pixel font rendering, backdrop-filter variance, SVG stroke rounding at small scale.
**Developer action:** Document in design system. No CSS fix available unless a custom polyfill is explicitly planned.
**Report section:** Browser Limitations block (separate section after main findings).

---

## RENDER_ARTIFACT

**Definition:** The difference is explained by JPEG/PNG compression, color profile mismatch, screenshot scale noise, or other capture-side artifact. The implementation is likely correct.
**Developer action:** None. Re-capture with lossless PNG if verification is needed.
**Report section:** Silently discarded. Do not include in any section.

---

## DATA_MISMATCH

**Definition:** The visual difference is driven by different content (text, row count, images) between Figma and browser — not by layout or style errors.
**Examples:** Figma shows 5 table rows, browser shows 3. Figma uses placeholder text, browser shows real names.
**Developer action:** Re-evaluate zone with matching data. The layout/style may be correct.
**Report section:** Main findings body with a note that data parity is required for confirmation.

---

## DESIGN_AMBIGUITY

**Definition:** The Figma design does not specify this visual state, breakpoint, or condition, making comparison impossible or meaningless.
**Examples:** Figma shows empty state, browser shows populated; Figma does not define the hover style being compared.
**Developer action:** Clarify with designer and create a design spec for this state.
**Report section:** Low Confidence block, labeled "needs design spec".

---

## UNKNOWN

**Definition:** The difference is real and visible, but the cause cannot be determined from screenshots alone. DevTools inspection is required.
**When to use:** Confidence BAJA, or no cause above maps cleanly.
**Developer action:** Inspect in DevTools before deciding whether to fix.
**Report section:** Low Confidence block, labeled "requires DevTools".

---

## Routing summary

| Cause | Main findings | Browser Limitations | Low Confidence | Discard |
|---|---|---|---|---|
| IMPL_ERROR (ALTA/MEDIA) | ✓ | | | |
| IMPL_ERROR (BAJA) → UNKNOWN | | | ✓ | |
| BROWSER_LIMIT | | ✓ | | |
| RENDER_ARTIFACT | | | | ✓ |
| DATA_MISMATCH | ✓ | | | |
| DESIGN_AMBIGUITY | | | ✓ | |
| UNKNOWN | | | ✓ | |
