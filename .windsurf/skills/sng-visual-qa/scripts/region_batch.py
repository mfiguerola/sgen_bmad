# /// script
# requires-python = ">=3.9"
# dependencies = ["Pillow>=10.0"]
# ///
#!/usr/bin/env python3
"""
region_batch.py — A2.2.5 Phase 2 (Region batch).

For every check across every zone in the input JSON, sample the dominant
non-white color inside f_rect (Figma) and b_rect (browser) and emit a verdict:
ARTIFACT / REVIEW / UNCERTAIN / FAILED.

Input JSON shape:
  {
    "zones": [
      {
        "name": "page-header",
        "checks": [
          {"label": "primary-cta-bg", "f_rect": [x1, y1, x2, y2], "b_rect": [x1, y1, x2, y2]},
          ...
        ]
      },
      ...
    ]
  }

Usage:
  python3 skills/sng-visual-qa/scripts/region_batch.py --input /tmp/vqa_region_input.json
"""
import argparse
import json
import os
import sys
import threading
from collections import Counter

TIMEOUT_SEC     = 60.0
WHITE_THRESHOLD = 235
SAMPLE_STEP     = 3


def _make_killer(seconds: float) -> threading.Timer:
    def _kill():
        print("\n=== REGION BATCH: TIMEOUT ===", flush=True)
        print(f"Aborted after {seconds}s. Reduce check count or shrink rects if this recurs.", flush=True)
        os._exit(2)
    t = threading.Timer(seconds, _kill)
    t.daemon = True
    return t


def _dominant_color(img, x1, y1, x2, y2, step=SAMPLE_STEP):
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


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--figma",   default="sng-visual-qa-output/screenshots/figma-current.png")
    p.add_argument("--browser", default="sng-visual-qa-output/screenshots/browser-current.png")
    p.add_argument("--timeout", type=float, default=TIMEOUT_SEC)
    args = p.parse_args()

    killer = _make_killer(args.timeout)
    killer.start()

    try:
        with open(args.input) as f:
            payload = json.load(f)
    except Exception as e:
        print(f"=== REGION BATCH: INPUT READ FAILED — {type(e).__name__}: {e} ===", flush=True)
        killer.cancel()
        return 1

    try:
        from PIL import Image
        figma   = Image.open(args.figma).convert("RGB")
        browser = Image.open(args.browser).convert("RGB")
    except Exception as e:
        print(f"=== REGION BATCH: IMAGE LOAD FAILED — {type(e).__name__}: {e} ===", flush=True)
        killer.cancel()
        return 1

    print("=== REGION BATCH RESULTS ===")
    zones = payload.get("zones", [])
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
                cf = _dominant_color(figma,   *f_rect)
                cb = _dominant_color(browser, *b_rect)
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

    killer.cancel()
    return 0


if __name__ == "__main__":
    sys.exit(main())
