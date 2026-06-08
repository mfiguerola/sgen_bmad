# /// script
# requires-python = ">=3.9"
# ///
#!/usr/bin/env python3
"""
init_session.py — initialize sng-visual-qa-output/vqa-session.json.

The agent writes a JSON file with the session config (the `session` sub-object).
This script wraps it with the empty manifest/findings/bg_scans skeleton and
writes the result to disk.

Usage:
  python3 skills/sng-visual-qa/scripts/init_session.py --input /tmp/vqa_session_init.json
"""
import argparse
import json
import os
import sys

DEFAULT_SESSION = {
    "view_name": "",
    "date": "",
    "fast_mode": False,
    "mcp_direct": False,
    "capture_mode": "MCP",
    "comparison_mode": "FIGMA_VS_BROWSER",
    "focused_zones": [],
    "url_a": "",
    "url_b": "",
    "figma_dims": [0, 0],
    "browser_dims": [0, 0],
    "report_path": "",
    "communication_language": "",
}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, help="JSON file with session config")
    p.add_argument("--output", default="sng-visual-qa-output/vqa-session.json")
    args = p.parse_args()

    try:
        with open(args.input) as f:
            cfg = json.load(f)
    except Exception as e:
        print(f"SESSION: input read failed — {type(e).__name__}: {e}", file=sys.stderr)
        return 1

    session = {"session": dict(DEFAULT_SESSION), "manifest": {}, "findings": [], "bg_scans": {}}
    session["session"].update(cfg)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(session, f, indent=2, ensure_ascii=False)

    print(f"SESSION: initialized at {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
