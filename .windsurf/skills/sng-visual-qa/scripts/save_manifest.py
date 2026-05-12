# /// script
# requires-python = ">=3.9"
# ///
#!/usr/bin/env python3
"""
save_manifest.py — persist Phase 1 manifest to vqa-session.json under the
`manifest` key.

The agent writes the manifest as a JSON file (`zones`, `active_aspects`,
`special_flags`, `gate`, `validity`, `focused_zones`) and invokes this script.

Usage:
  python3 skills/sng-visual-qa/scripts/save_manifest.py --input /tmp/vqa_manifest.json
"""
import argparse
import json
import os
import sys


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, help="JSON file with manifest data")
    p.add_argument("--session", default="sng-visual-qa-output/vqa-session.json")
    args = p.parse_args()

    try:
        with open(args.input) as f:
            manifest = json.load(f)
    except Exception as e:
        print(f"SESSION: input read failed — {type(e).__name__}: {e}", file=sys.stderr)
        return 1

    if not os.path.exists(args.session):
        print(f"SESSION: file not found at {args.session}", file=sys.stderr)
        return 1

    with open(args.session) as f:
        session = json.load(f)
    session["manifest"] = manifest
    with open(args.session, "w") as f:
        json.dump(session, f, indent=2, ensure_ascii=False)

    print("SESSION: manifest saved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
