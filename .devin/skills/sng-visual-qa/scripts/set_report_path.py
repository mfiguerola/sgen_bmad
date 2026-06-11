# /// script
# requires-python = ">=3.9"
# ///
#!/usr/bin/env python3
"""
set_report_path.py — write REPORT_PATH into session.session.report_path.

Usage:
  python3 skills/sng-visual-qa/scripts/set_report_path.py --path sng-visual-qa-output/qa-report-dashboard-2026-05-12-v1.html
"""
import argparse
import json
import os
import sys


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--path", required=True, help="The REPORT_PATH to persist")
    p.add_argument("--session", default="sng-visual-qa-output/vqa-session.json")
    args = p.parse_args()

    if not os.path.exists(args.session):
        print(f"SESSION: file not found at {args.session}", file=sys.stderr)
        return 1

    with open(args.session) as f:
        s = json.load(f)
    s.setdefault("session", {})["report_path"] = args.path
    with open(args.session, "w") as f:
        json.dump(s, f, indent=2, ensure_ascii=False)

    print("SESSION: report_path updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
