# /// script
# requires-python = ">=3.9"
# ///
#!/usr/bin/env python3
"""
resolve_report_path.py — compute the next-available REPORT_PATH for a given
view + date. Prints the resolved path to stdout (one line, no trailing extras).

Naming pattern: <dir>/qa-report-<view>-<date>-v<N>.html

Usage:
  python3 skills/sng-visual-qa/scripts/resolve_report_path.py --view dashboard --date 2026-05-12
"""
import argparse
import os
import sys


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--view", required=True)
    p.add_argument("--date", required=True)
    p.add_argument("--dir", default="sng-visual-qa-output")
    args = p.parse_args()

    base = f"{args.dir}/qa-report-{args.view}-{args.date}"
    v = 1
    while os.path.exists(f"{base}-v{v}.html"):
        v += 1
    print(f"{base}-v{v}.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
