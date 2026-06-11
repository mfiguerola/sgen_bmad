# /// script
# requires-python = ">=3.9"
# ///
#!/usr/bin/env python3
"""
append_finding.py — append a finding record to vqa-session.json.

The agent writes the finding record as a JSON file (id, zone, element,
severity, aspect, cause, confidence, figma, browser, delta, color_sample,
css_candidate, impact, suggested_fix) and invokes this script.

Usage:
  python3 skills/sng-visual-qa/scripts/append_finding.py --input /tmp/vqa_finding.json
"""
import argparse
import json
import os
import sys


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, help="JSON file with the finding record")
    p.add_argument("--session", default="sng-visual-qa-output/vqa-session.json")
    args = p.parse_args()

    try:
        with open(args.input) as f:
            finding = json.load(f)
    except Exception as e:
        print(f"SESSION: input read failed — {type(e).__name__}: {e}", file=sys.stderr)
        return 1

    session = {"findings": []}
    if os.path.exists(args.session):
        with open(args.session) as f:
            session = json.load(f)
    session.setdefault("findings", []).append(finding)
    with open(args.session, "w") as f:
        json.dump(session, f, indent=2, ensure_ascii=False)

    print(f"SESSION: finding appended ({len(session['findings'])} total)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
