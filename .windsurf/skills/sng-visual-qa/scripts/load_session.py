# /// script
# requires-python = ">=3.9"
# ///
#!/usr/bin/env python3
"""
load_session.py — print a one-line summary of vqa-session.json for Phase 3.

Usage:
  python3 skills/sng-visual-qa/scripts/load_session.py
"""
import argparse
import json
import os
import sys


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--session", default="sng-visual-qa-output/vqa-session.json")
    args = p.parse_args()

    if not os.path.exists(args.session):
        print("SESSION NOT FOUND — using conversational state")
        return 0

    with open(args.session) as f:
        s = json.load(f)
    n_findings = len(s.get("findings", []))
    view = s.get("session", {}).get("view_name", "?")
    print(f"SESSION LOADED: {n_findings} findings  view={view}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
