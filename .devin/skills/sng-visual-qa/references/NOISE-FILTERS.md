# Noise Filters — Known False Positives

This file lists visual differences that are **not implementation errors** and must NOT be reported as findings in the main report. Check this file before creating any finding in Step 2.

If a difference matches a filter, classify it with the appropriate cause from CAUSE-TAXONOMY.md and route to the correct section — never to the main findings body.

---

## 0. Structural Container Backgrounds — NOT a noise filter

**What it looks like:** The background of a panel, card, content-area, sidebar, or wrapper appears visually similar between Figma and browser — both look approximately white or light gray.

**Why it is NOT noise:** Near-white backgrounds (#D8–#F5) are perceptually indistinguishable by visual inspection at screenshot resolution. This is a perception limitation, not a property of the difference itself. The difference may be real and architecturally significant (e.g., a design token for `surface-elevated` that was not applied).

**Rule:** Do NOT apply any noise filter to structural container backgrounds. These are evaluated exclusively by A2.1.5 (MANDATORY SURFACE SCAN) using its own threshold (median_diff > 8 = IMPL_ERROR). The filters in sections 1–8 below do not apply to zone-background-check results.

**Anti-pattern to avoid:** *"The background looks white in both images, so I'll mark this color difference as RENDER_ARTIFACT."* — This reasoning is invalid for container backgrounds. Only element-level sampling (icons, buttons, text strokes) uses the ±5 RENDER_ARTIFACT rule.

---

## 1. Squircle / Corner Smoothing

**What it looks like:** Corners in Figma appear smoother than CSS `border-radius` — the curve eases in and out rather than following a simple arc.

**Why it happens:** Figma's `corner smoothing` (superellipse / squircle) has no native CSS equivalent. The closest approximation requires `clip-path` with a custom SVG or a third-party library.

**Rule:** If the design uses corner smoothing and the browser uses standard `border-radius`, the difference is `BROWSER_LIMIT`. Do not report as `IMPL_ERROR` unless the project explicitly implements smooth corners and they are wrong.

---

## 2. Sub-pixel Text Rendering / Font Hinting

**What it looks like:** Text in browser looks slightly heavier, lighter, or differently spaced than in Figma — especially at small sizes (< 16px) or thin weights.

**Why it happens:** Figma renders with its own text engine on macOS. Browsers apply OS-level font hinting, sub-pixel anti-aliasing, and `-webkit-font-smoothing`. This is a rendering environment difference, not a CSS error.

**Rule:** If the text reads correctly and the font family/weight hierarchy is correct, sub-pixel differences are `BROWSER_LIMIT`. Only flag typography if weight or size hierarchy is clearly wrong.

---

## 3. JPEG / PNG Compression Color Drift

**What it looks like:** A sampled color from a browser screenshot differs from the Figma export by a few channels RGB.

**Why it happens:** PNG compression, JPEG quantization, and color profile mismatches introduce color noise. Not a CSS difference.

**Rule:** Color differences ≤ ±5 channels in all three RGB channels = `RENDER_ARTIFACT` → discard. Only report if difference is > ±5 channels AND the zone shows no visible compression artifacts (blockiness, banding, color noise).

> **STRUCTURAL BACKGROUND EXCEPTION — this exception has priority over the ±5 rule above:**
>
> A near-white or near-gray container background found by the A2.1.5 MANDATORY SURFACE SCAN is **never** compression noise. Do not apply the ±5 rule to zone-background-check results.
>
> **Confirmed real-world example**: a panel with `background-color: #F0F0F0` (RGB 240, 240, 240) in the browser vs `background: #FFFFFF` (white) in Figma. Max channel diff = 15. The ±5 rule would silently discard this as `RENDER_ARTIFACT` — but it is a real `IMPL_ERROR`: the panel has a gray tint that is architecturally different from white, visually detectable under ambient light, and represents a missing design token application.
>
> **Rule for A2.1.5 results**: median_diff > 8 → `IMPL_ERROR`. This threshold applies only to zone-background-check results, not to element-level sampling.
>
> **Why the ±5 rule does not apply here**: JPEG/PNG compression artifacts affect pixels in compressed regions (edges, gradients, high-frequency areas). Structural container backgrounds are large, flat, uniform fills — they are not subject to compression artifacts of that magnitude. A median_diff of 9–20 on a flat fill is a real color difference, not noise.
>
> **Range reminder**: `#D8–#F5` (RGB channels 216–245) covers the entire "near-white" spectrum. `#F0F0F0` vs `#FFFFFF` is a 15-channel difference that defines "gray-tinted panel" vs "white panel" — always a finding.

---

## 4. Anti-aliasing on Borders and Dividers

**What it looks like:** A 1px border in Figma looks crisp; in browser it appears slightly blurry or renders as a blurred ~0.5–1.5px line.

**Why it happens:** Sub-pixel rendering and device pixel ratio differences. Especially visible on non-retina displays.

**Rule:** Border blur differences < 1px visual thickness = `BROWSER_LIMIT`. Not actionable.

---

## 5. Shadow Density — Figma Absolute Color vs CSS RGBA

**What it looks like:** A shadow in Figma appears slightly more or less dense than the same shadow in browser, even when color values seem to match.

**Why it happens:** Figma allows shadow colors defined as absolute colors with opacity set separately from the alpha channel. CSS `box-shadow` uses rgba in one value. Conversions are lossy when the original Figma value used layer opacity.

**Rule:** If the shadow is present and directionally correct but slightly different in density (< 20% visual difference), classify as `RENDER_ARTIFACT`. Report as `IMPL_ERROR` only if the design specifies an exact shadow value that can be verified and the difference is clearly larger.

---

## 6. Background Blur / Backdrop Filter

**What it looks like:** A frosted glass or blurred background panel in Figma appears differently blurred in browser — different radius, or not blurred on some browsers.

**Why it happens:** `backdrop-filter: blur()` has varying browser support and rendering quality. Figma's blur radius does not map 1:1 to CSS blur radius.

**Rule:** Blur radius differences are `BROWSER_LIMIT`. Complete absence of blur when it should be present is `IMPL_ERROR`.

---

## 7. Icon Stroke Width at Small Scale

**What it looks like:** An icon at 16–20px appears slightly thicker or thinner in browser vs Figma.

**Why it happens:** SVG stroke rendering at small scales is subject to sub-pixel rounding. Particularly visible with stroke-based icon sets at odd pixel sizes.

**Rule:** If the icon is identifiable and stroke weight appears within ±0.5px visual, this is `BROWSER_LIMIT`. Only flag if stroke weight clearly changes the visual character of the icon.

> **EXCEPTION — overall icon size (not stroke) — has priority over the rule above:**
>
> When the **entire icon footprint** (its rendered bounding box, not just its stroke) is visibly larger or smaller than the design — e.g., 16px in browser vs 24px in Figma — this is **NEVER** `BROWSER_LIMIT`. It is `IMPL_ERROR`.
>
> **Stroke vs size — how to distinguish:**
> - **Stroke difference** — the icon footprint is the same size; only the line weight reads thicker/thinner. Sub-pixel rendering issue → `BROWSER_LIMIT`.
> - **Size difference** — the icon footprint scales as a whole; the relationship to neighbouring text labels or sibling icons visibly changes (different gap-to-label ratio, different line-height occupation, different alignment to baseline). Implementation issue → `IMPL_ERROR`.
>
> **Confirmed real-world failure mode**: an agent writes `<Icon size="24" />` or sets a tailwind class like `text-2xl`, but the actual size class (`w-6 h-6`, `text-2xl`, `[&>svg]:size-6`, etc.) is missing, misspelled, overridden by a parent rule, or shadowed by component-library defaults. The rendered icon falls back to its default (often 16px or 1em). The CSS source still **looks correct** to dev/review agents — only the visual capture reveals the regression. The skill must report this as `IMPL_ERROR` regardless of any sub-pixel stroke noise that may also be present.
>
> **Threshold for icon size finding**:
> - ≥ 15% size difference relative to the icon's container OR to neighbouring elements (text labels, sibling icons in the same row) → `IMPL_ERROR`, severity per zone importance (CRÍTICO if main CTA / nav, NOTABLE otherwise).
> - `CSS candidate` should list the most likely culprits: `width` / `height`, size utility class (`w-*`, `h-*`, `size-*`, `text-*`), `font-size` for icon-fonts, or container clamp pattern.
> - The ±0.5px stroke tolerance from the rule above does **not** apply when the whole icon footprint is off.
>
> **Why this exception matters**: this is the single most common visual regression introduced by code-only review loops. Dev and review agents that inspect markup/CSS without rendering give such tasks a green light because the source declares the right size. The sng-visual-qa skill is the only step that catches it. Suppressing it under "icon stroke noise" would defeat the skill's main purpose.

---

## 8. Content Below the Figma Frame Height

**What it looks like:** The browser screenshot is taller than the Figma frame and contains content not shown in the design.

**Why it happens:** Figma frames are fixed-height viewports; the browser captures a scrollable page.

**Rule:** Ignore everything below the Figma frame height. Not a finding of any kind.

---

## Application

Before creating any finding:
1. Does the observed difference match any filter above?
2. If yes → assign the corresponding cause from CAUSE-TAXONOMY.md and route appropriately.
3. If no → proceed with normal finding creation.
