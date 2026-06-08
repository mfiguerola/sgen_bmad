# /// script
# requires-python = ">=3.9"
# dependencies = ["Pillow>=10.0"]
# ///

#!/usr/bin/env python3
"""
verify-image.py — sng-visual-qa persistence proof script.

Validates that an image file exists, is non-empty, is a valid image, and has non-zero dimensions.

Default output (human-readable, backward-compatible):
  PROOF: OK | PNG | 1440x900 px | 234.5 KB
  PROOF: FAIL — <reason>

JSON output (--json flag):
  {"status": "ok", "format": "PNG", "width": 1440, "height": 900, "size_kb": 234.5}
  {"status": "fail", "reason": "<reason>"}

Exits with code 0 on success, 1 on failure.

Usage:
  python3 skills/sng-visual-qa/scripts/verify-image.py <path-to-image>
  python3 skills/sng-visual-qa/scripts/verify-image.py <path-to-image> --json
"""
import argparse
import json
import os
import sys


def verify(path: str) -> dict:
    """Verify image and return result dict with status/error fields."""
    if not os.path.exists(path):
        return {"status": "fail", "reason": f"file not found: {path}"}

    size_bytes = os.path.getsize(path)
    if size_bytes == 0:
        return {"status": "fail", "reason": f"file is 0 bytes: {path}"}

    try:
        from PIL import Image
    except ImportError:
        return {"status": "fail", "reason": "Pillow not installed — run: pip install Pillow"}

    try:
        img = Image.open(path)
        img.verify()
    except Exception as e:
        return {"status": "fail", "reason": f"image decode error: {e}"}

    try:
        with Image.open(path) as img:
            w, h = img.size
            fmt = img.format or "UNKNOWN"
    except Exception as e:
        return {"status": "fail", "reason": f"could not read dimensions: {e}"}

    if w == 0 or h == 0:
        return {"status": "fail", "reason": f"zero dimension: {w}x{h}"}

    return {
        "status": "ok",
        "format": fmt,
        "width": w,
        "height": h,
        "size_kb": round(size_bytes / 1024, 1),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify that an image file is valid and report its dimensions.",
    )
    parser.add_argument("path", help="Path to the image file to verify")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output result as JSON instead of PROOF: line",
    )
    args = parser.parse_args()

    result = verify(args.path)

    if args.json:
        print(json.dumps(result))
    else:
        if result["status"] == "ok":
            print(
                f"PROOF: OK | {result['format']} | {result['width']}x{result['height']} px"
                f" | {result['size_kb']} KB"
            )
        else:
            print(f"PROOF: FAIL — {result['reason']}")

    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
