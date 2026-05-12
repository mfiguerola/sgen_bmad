# /// script
# requires-python = ">=3.9"
# dependencies = ["Pillow>=10.0"]
# ///
#!/usr/bin/env python3
"""
validate_captures.py — Phase 0.D blocking validation.

Confirms both captures exist on disk, decode correctly, have non-zero
dimensions, and pass the width gate (|figma_w - browser_w| ≤ max-width-diff).

Default output (human-readable, backward-compatible):
  FILES: OK | figma   | PNG | 1440x900 px | 234.5 KB
  FILES: OK | browser | PNG | 1440x900 px | 256.7 KB
  width_diff=0px
  WIDTH_CHECK=PASS

In MCP-DIRECT mode (figma file does not exist on disk), provide figma dims
from `get_metadata` via --figma-width / --figma-height; the script skips the
file check for the figma side.

Exits 0 on success, 1 on any failure.

Usage:
  python3 skills/sng-visual-qa/scripts/validate_captures.py
  python3 skills/sng-visual-qa/scripts/validate_captures.py --mcp-direct --figma-width 1440 --figma-height 900
"""
import argparse
import os
import sys


def _check(label: str, path: str) -> tuple | None:
    if not os.path.exists(path):
        print(f"FILES: FAIL — {label} not found at {path}")
        return None
    size = os.path.getsize(path)
    if size == 0:
        print(f"FILES: FAIL — {label} is 0 bytes")
        return None
    try:
        from PIL import Image
        with Image.open(path) as img:
            w, h = img.size
            fmt = img.format or "UNKNOWN"
    except Exception as e:
        print(f"FILES: FAIL — {label} decode error: {e}")
        return None
    if w == 0 or h == 0:
        print(f"FILES: FAIL — {label} zero dimension: {w}x{h}")
        return None
    print(f"FILES: OK | {label:7s} | {fmt} | {w}x{h} px | {size/1024:.1f} KB")
    return (w, h, fmt, size)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--figma", default="sng-visual-qa-output/screenshots/figma-current.png")
    p.add_argument("--browser", default="sng-visual-qa-output/screenshots/browser-current.png")
    p.add_argument("--mcp-direct", action="store_true",
                   help="Skip the figma file check; use --figma-width/--figma-height instead.")
    p.add_argument("--figma-width", type=int, default=0)
    p.add_argument("--figma-height", type=int, default=0)
    p.add_argument("--max-width-diff", type=int, default=24)
    args = p.parse_args()

    try:
        import PIL  # noqa: F401
    except ImportError:
        print("FILES: FAIL — Pillow not installed (run: pip3 install Pillow)")
        return 1

    if args.mcp_direct:
        if args.figma_width <= 0 or args.figma_height <= 0:
            print("FILES: FAIL — --mcp-direct requires --figma-width and --figma-height (both > 0)")
            return 1
        figma_w = args.figma_width
        print(f"FILES: OK | figma   | (mcp-direct, from metadata) | {figma_w}x{args.figma_height} px")
        browser = _check("browser", args.browser)
        if browser is None:
            return 1
        browser_w = browser[0]
    else:
        figma = _check("figma",   args.figma)
        if figma is None:
            return 1
        browser = _check("browser", args.browser)
        if browser is None:
            return 1
        figma_w = figma[0]
        browser_w = browser[0]

    diff = abs(figma_w - browser_w)
    print(f"width_diff={diff}px")
    if diff <= args.max_width_diff:
        print("WIDTH_CHECK=PASS")
        return 0
    print(f"WIDTH_CHECK=FAIL — difference of {diff}px exceeds the {args.max_width_diff}px margin")
    return 1


if __name__ == "__main__":
    sys.exit(main())
