# /// script
# requires-python = ">=3.9"
# dependencies = ["Pillow>=10.0"]
# ///
#!/usr/bin/env python3
"""
discovery_batch.py — A2.2.5 Phase 1 (Discovery).

For every zone in the input JSON, scan both captures on a coarse grid and emit
the first MAX_POINTS non-white pixels per side. The agent uses these as anchors
for the region batch (Phase 2).

Input JSON shape:
  {
    "zones": [
      {"name": "page-header",  "f_box": [x1, y1, x2, y2], "b_box": [x1, y1, x2, y2]},
      ...
    ]
  }

Usage:
  python3 skills/sng-visual-qa/scripts/discovery_batch.py --input /tmp/vqa_discovery_input.json
"""
import argparse
import json
import os
import sys
import threading

TIMEOUT_SEC     = 60.0
WHITE_THRESHOLD = 235
SCAN_STEP       = 8
MAX_POINTS      = 20


def _make_killer(seconds: float) -> threading.Timer:
    def _kill():
        print("\n=== DISCOVERY BATCH: TIMEOUT ===", flush=True)
        print(f"Aborted after {seconds}s. Reduce zone count or shrink boxes if this recurs.", flush=True)
        os._exit(2)
    t = threading.Timer(seconds, _kill)
    t.daemon = True
    return t


def _scan_regions(img, x1, y1, x2, y2, step=SCAN_STEP):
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


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True)
    p.add_argument("--figma",   default="sng-visual-qa-output/screenshots/figma-current.png")
    p.add_argument("--browser", default="sng-visual-qa-output/screenshots/browser-current.png")
    p.add_argument("--timeout", type=float, default=TIMEOUT_SEC)
    p.add_argument("--max-points", type=int, default=MAX_POINTS)
    args = p.parse_args()

    killer = _make_killer(args.timeout)
    killer.start()

    try:
        with open(args.input) as f:
            payload = json.load(f)
    except Exception as e:
        print(f"=== DISCOVERY BATCH: INPUT READ FAILED — {type(e).__name__}: {e} ===", flush=True)
        killer.cancel()
        return 1

    try:
        from PIL import Image
        figma   = Image.open(args.figma).convert("RGB")
        browser = Image.open(args.browser).convert("RGB")
    except Exception as e:
        print(f"=== DISCOVERY BATCH: IMAGE LOAD FAILED — {type(e).__name__}: {e} ===", flush=True)
        killer.cancel()
        return 1

    print("=== DISCOVERY BATCH RESULTS ===")
    zones = payload.get("zones", [])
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
            f_pts = _scan_regions(figma,   *f_box)
            b_pts = _scan_regions(browser, *b_box)
            print(f"figma   non-white points: {len(f_pts)}")
            for x, y, hex_val in f_pts[:args.max_points]:
                print(f"  figma   ({x:4d},{y:4d}) → {hex_val}")
            print(f"browser non-white points: {len(b_pts)}")
            for x, y, hex_val in b_pts[:args.max_points]:
                print(f"  browser ({x:4d},{y:4d}) → {hex_val}")
        except Exception as e:
            print(f"FAILED — {type(e).__name__}: {e}")
    print("\n=== END DISCOVERY BATCH ===")

    killer.cancel()
    return 0


if __name__ == "__main__":
    sys.exit(main())
