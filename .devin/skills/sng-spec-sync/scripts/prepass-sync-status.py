#!/usr/bin/env python3
"""
prepass-sync-status.py

Deterministic prepass to find done-but-unsynced stories for Mira's DD capability.

Replaces the LLM-driven YAML + markdown table cross-reference described in
references/01-detect-drift.md §1 (auto-detect mode).

Inputs:
- sprint-status.yaml — BMAD sprint status with `stories:` entries containing `status:` fields
- trace.md (optional) — Mira's idempotency log; reads `## Consumed sources` table
- implementation-artifacts (optional) — directory where story files live; when
  provided, each unsynced story key is resolved to a real file path so DD/ST
  can flag naming mismatches before they cause downstream failures.

Output: JSON to stdout. The LLM consumes the result and decides next action.

Usage:
    python3 prepass-sync-status.py \
        --sprint-status <path-to-sprint-status.yaml> \
        [--trace <path-to-trace.md>] \
        [--implementation-artifacts <path-to-impl-dir>]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sprint-status", required=True, type=Path)
    p.add_argument("--trace", type=Path, default=None)
    p.add_argument("--implementation-artifacts", type=Path, default=None)
    return p.parse_args()


def load_yaml(path: Path) -> dict:
    """
    Minimal YAML loader. Avoids dependency on PyYAML.

    Supports the BMAD sprint-status structure:
        epics:
          - id: epic-1
            stories:
              - key: story-1.1
                status: done
              - key: story-1.2
                status: in-progress

    For unknown shapes we fall back to a permissive line scan that extracts
    `key:` / `status:` pairs and pairs them positionally.
    """
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise SystemExit(json.dumps({"error": f"cannot read sprint-status: {exc}"}))

    # Try real YAML first if available
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text) or {}
    except ImportError:
        pass

    return _parse_minimal_yaml(text)


_KEY_RE = re.compile(r"^\s*-?\s*(?:key|id|story_key|story_id)\s*:\s*(.+?)\s*$", re.IGNORECASE)
_STATUS_RE = re.compile(r"^\s*status\s*:\s*(.+?)\s*$", re.IGNORECASE)


def _parse_minimal_yaml(text: str) -> dict:
    """
    Permissive line scan: pair the most recent `key:`/`id:` with the next `status:`
    seen at >= same indentation. Good enough for the BMAD sprint-status shape.
    """
    stories: list[dict] = []
    pending_key: str | None = None
    for raw in text.splitlines():
        # Strip comments
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        km = _KEY_RE.match(line)
        if km:
            pending_key = km.group(1).strip().strip('"').strip("'")
            continue
        sm = _STATUS_RE.match(line)
        if sm and pending_key is not None:
            stories.append({
                "key": pending_key,
                "status": sm.group(1).strip().strip('"').strip("'").lower(),
            })
            pending_key = None
    return {"stories": stories}


def extract_done_story_keys(parsed: dict) -> list[str]:
    """
    Walk the parsed structure and return all story keys with status=done.
    Tolerates both flat (`stories: [...]`) and nested (`epics: [{stories: [...]}]`)
    shapes.
    """
    done: list[str] = []
    seen: set[str] = set()

    def visit(node):
        if isinstance(node, dict):
            key = node.get("key") or node.get("id") or node.get("story_key") or node.get("story_id")
            status = node.get("status")
            if key and isinstance(status, str) and status.lower() == "done":
                k = str(key).strip()
                if k and k not in seen:
                    seen.add(k)
                    done.append(k)
            for v in node.values():
                visit(v)
        elif isinstance(node, list):
            for item in node:
                visit(item)

    visit(parsed)
    return done


_TRACE_HEADING_RE = re.compile(r"^##\s+Consumed\s+sources\s*$", re.IGNORECASE | re.MULTILINE)
_TRACE_NEXT_HEADING_RE = re.compile(r"^##\s+", re.MULTILINE)


def parse_trace_rows(trace_path: Path | None) -> list[dict]:
    """
    Read `## Consumed sources` table from trace.md and return one dict per row.

    Table shape (from 02-sync-story.md):
        | run-id | scope | source | sections |
        |--------|-------|--------|----------|
        | 2026-05-10T1430Z | story-3.2 | path/to/story.md | Dev Notes, ... |

    Each returned dict has keys `run_id`, `scope`, `source`, `sections`
    (missing columns become empty strings). Header / separator / blank rows
    are skipped.
    """
    if not trace_path or not trace_path.exists():
        return []
    try:
        text = trace_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    m = _TRACE_HEADING_RE.search(text)
    if not m:
        return []
    section = text[m.end():]
    next_h = _TRACE_NEXT_HEADING_RE.search(section)
    if next_h:
        section = section[: next_h.start()]

    rows: list[dict] = []
    for line in section.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        if cells[0].lower() in {"run-id", "runid", "run_id"} or set(cells[0]) <= {"-", ":", " "}:
            continue
        # Pad missing columns so callers can rely on the shape
        while len(cells) < 4:
            cells.append("")
        rows.append({
            "run_id": cells[0],
            "scope": cells[1],
            "source": cells[2],
            "sections": cells[3],
        })
    return rows


def parse_trace_consumed(trace_path: Path | None) -> set[str]:
    """Return the set of scopes already consumed (column 2)."""
    return {row["scope"] for row in parse_trace_rows(trace_path) if row["scope"]}


def resolve_story_path(impl_dir: Path, key: str) -> tuple[str | None, list[str]]:
    """
    Resolve a story key to a real file path under `impl_dir`.

    BMAD story files typically follow `{key}-{slug}.md` (e.g. `story-3.2-auth.md`),
    but some projects normalize dots to dashes (`story-3-2-auth.md`). We try both.

    Returns `(path, all_candidates)`:
    - `path` is the single best match (shortest filename — most specific), or None.
    - `all_candidates` lists every match found (deduplicated) so callers can
      surface ambiguity if there is more than one.
    """
    if not impl_dir.exists() or not impl_dir.is_dir():
        return None, []

    seen: set[Path] = set()
    candidates: list[Path] = []

    for pattern in (f"{key}*.md", f"{key.replace('.', '-')}*.md"):
        for match in impl_dir.glob(pattern):
            if match in seen:
                continue
            seen.add(match)
            candidates.append(match)

    if not candidates:
        return None, []

    best = sorted(candidates, key=lambda p: (len(p.name), p.name))[0]
    return str(best), [str(c) for c in candidates]


def main() -> int:
    args = parse_args()
    if not args.sprint_status.exists():
        print(json.dumps({"error": f"sprint-status not found: {args.sprint_status}"}), file=sys.stderr)
        return 2

    parsed = load_yaml(args.sprint_status)
    done_keys = extract_done_story_keys(parsed)
    trace_rows = parse_trace_rows(args.trace)
    consumed = {row["scope"] for row in trace_rows if row["scope"]}
    unsynced = [k for k in done_keys if k not in consumed]

    payload: dict = {
        "done_total": len(done_keys),
        "consumed_total": len(consumed),
        "unsynced": unsynced,
        "unsynced_count": len(unsynced),
        "trace_present": bool(args.trace and args.trace.exists()),
    }

    if trace_rows:
        # Most-recent first — run-id strings sort chronologically (YYYY-MM-DDThhmmZ)
        sorted_rows = sorted(trace_rows, key=lambda r: r["run_id"], reverse=True)
        payload["trace_history"] = sorted_rows
        payload["last_sync_run_id"] = sorted_rows[0]["run_id"]
        # Last sync per scope (first occurrence in most-recent-first order wins)
        last_per_scope: dict[str, str] = {}
        for row in sorted_rows:
            scope = row["scope"]
            if scope and scope not in last_per_scope:
                last_per_scope[scope] = row["run_id"]
        payload["last_sync_per_scope"] = last_per_scope

    if args.implementation_artifacts is not None:
        resolved: list[dict] = []
        unresolved: list[str] = []
        ambiguous: list[dict] = []
        for key in unsynced:
            path, candidates = resolve_story_path(args.implementation_artifacts, key)
            resolved.append({"key": key, "path": path})
            if path is None:
                unresolved.append(key)
            elif len(candidates) > 1:
                ambiguous.append({"key": key, "candidates": candidates})
        payload["unsynced_resolved"] = resolved
        payload["unsynced_unresolved"] = unresolved
        payload["unsynced_ambiguous"] = ambiguous
        payload["implementation_artifacts_present"] = args.implementation_artifacts.exists()

    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
