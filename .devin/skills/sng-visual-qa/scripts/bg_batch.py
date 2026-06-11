# /// script
# requires-python = ">=3.9"
# dependencies = ["Pillow>=10.0"]
# ///
#!/usr/bin/env python3
"""
bg_batch.py — A2.1.5 MANDATORY SURFACE SCAN, batched form.

For every zone in the input JSON, sample 5 background points (4 inset corners
+ center) from each side and compare channel-wise. Emit one verdict per zone
(MATCH / UNCERTAIN / REVIEW / FAILED) and persist results to the session file
under `bg_scans` in a single write.

Input JSON shape:
  {
    "zones": [
      {"name": "page-header",  "f_box": [x1, y1, x2, y2], "b_box": [x1, y1, x2, y2]},
      {"name": "content-area", "f_box": [...],            "b_box": [...]}
    ]
  }

Usage:
  python3 skills/sng-visual-qa/scripts/bg_batch.py --input /tmp/vqa_bg_input.json
"""
import argparse
import json
import os
import sys
import threading

TIMEOUT_SEC = 60.0


def _make_killer(seconds: float) -> threading.Timer:
    def _kill():
        print("\n=== BG BATCH: TIMEOUT ===", flush=True)
        print(f"Aborted after {seconds}s. Partial results may be unreliable.", flush=True)
        os._exit(2)
    t = threading.Timer(seconds, _kill)
    t.daemon = True
    return t


def _sample_bg_points(img, x1, y1, x2, y2, margin=8):
    w, h = img.size
    x1, y1 = max(0, int(x1)), max(0, int(y1))
    x2, y2 = min(w - 1, int(x2)), min(h - 1, int(y2))
    if x2 <= x1 or y2 <= y1:
        return []
    pts = [
        (min(x1 + margin, w - 1), min(y1 + margin, h - 1)),
        (max(x2 - margin, 0),     min(y1 + margin, h - 1)),
        (min(x1 + margin, w - 1), max(y2 - margin, 0)),
        (max(x2 - margin, 0),     max(y2 - margin, 0)),
        ((x1 + x2) // 2,          (y1 + y2) // 2),
    ]
    px = img.load()
    return [(x, y, px[x, y]) for x, y in pts if 0 <= x < w and 0 <= y < h]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, help="JSON file with the zones to scan")
    p.add_argument("--figma",   default="sng-visual-qa-output/screenshots/figma-current.png")
    p.add_argument("--browser", default="sng-visual-qa-output/screenshots/browser-current.png")
    p.add_argument("--session", default="sng-visual-qa-output/vqa-session.json")
    p.add_argument("--timeout", type=float, default=TIMEOUT_SEC)
    args = p.parse_args()

    killer = _make_killer(args.timeout)
    killer.start()

    try:
        with open(args.input) as f:
            payload = json.load(f)
    except Exception as e:
        print(f"=== BG BATCH: INPUT READ FAILED — {type(e).__name__}: {e} ===", flush=True)
        killer.cancel()
        return 1

    try:
        from PIL import Image
        figma   = Image.open(args.figma).convert("RGB")
        browser = Image.open(args.browser).convert("RGB")
    except Exception as e:
        print(f"=== BG BATCH: IMAGE LOAD FAILED — {type(e).__name__}: {e} ===", flush=True)
        killer.cancel()
        return 1

    results: dict = {}
    for zone in payload.get("zones", []):
        name = (zone.get("name") or "?").strip() or "?"
        try:
            f_box = zone.get("f_box") or []
            b_box = zone.get("b_box") or []
            if len(f_box) != 4 or len(b_box) != 4:
                raise ValueError("f_box and b_box must be [x1, y1, x2, y2]")
            f_pts = _sample_bg_points(figma,   *f_box)
            b_pts = _sample_bg_points(browser, *b_box)
            if not f_pts or not b_pts:
                results[name] = {
                    "background_sampled": "NO", "result": "FAILED",
                    "median_diff": 0, "outlier_count": 0,
                    "figma": "", "browser": "",
                    "error": "empty sample set (box outside image bounds or degenerate)",
                }
                continue
            pairs, diffs = [], []
            for (xf, yf, (rf, gf, bf)), (xb, yb, (rb, gb, bb)) in zip(f_pts, b_pts):
                d = max(abs(rf - rb), abs(gf - gb), abs(bf - bb))
                diffs.append(d)
                pairs.append({
                    "diff": d,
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
                "background_sampled": "YES", "result": verdict,
                "median_diff": median, "outlier_count": outliers,
                "figma":   rep["figma"],
                "browser": rep["browser"],
            }
        except Exception as e:
            results[name] = {
                "background_sampled": "NO", "result": "FAILED",
                "median_diff": 0, "outlier_count": 0,
                "figma": "", "browser": "",
                "error": f"{type(e).__name__}: {e}",
            }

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

    try:
        if os.path.exists(args.session):
            with open(args.session) as f:
                s = json.load(f)
            s.setdefault("bg_scans", {})
            for name, r in results.items():
                s["bg_scans"][name] = {
                    "background_sampled": r["background_sampled"],
                    "result":              r["result"],
                    "median_diff":         r["median_diff"],
                    "figma":               r["figma"],
                    "browser":             r["browser"],
                }
            with open(args.session, "w") as f:
                json.dump(s, f, indent=2, ensure_ascii=False)
            print(f"SESSION: {len(results)} bg_scan(s) persisted")
        else:
            print("SESSION: file not found — bg_scans NOT persisted")
    except Exception as e:
        print(f"SESSION: persist failed — {type(e).__name__}: {e}")

    killer.cancel()
    return 0


if __name__ == "__main__":
    sys.exit(main())
