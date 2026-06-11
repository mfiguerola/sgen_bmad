#!/usr/bin/env bash
# get-next-adr-number.sh
#
# Emit the next zero-padded ADR number for a directory of ADR-*.md files.
# Used by SS and SE when writing ADRs from approved EA findings.
#
# Usage:
#     get-next-adr-number.sh <adr_location>
#
# Output (stdout): the next sequential number, zero-padded to 3 digits (e.g. 001, 017).
# Works whether <adr_location> is empty, missing, or fully populated.
#
# When multiple ADRs are written in a single run, callers must increment locally
# between writes — this script reads disk state, not in-flight numbers.

set -eu

if [[ $# -ne 1 ]]; then
  echo "usage: $0 <adr_location>" >&2
  exit 2
fi

adr_location="$1"

# `find` may fail when the directory is missing; the rest of the pipeline must
# still run so the empty/missing/populated cases all collapse to the same logic.
next=$(find "$adr_location" -maxdepth 1 -type f -name 'ADR-*.md' 2>/dev/null \
  | sed -E 's|.*/ADR-0*([0-9]+).*|\1|' \
  | sort -n | tail -1 || true)

printf "%03d\n" $(( ${next:-0} + 1 ))
