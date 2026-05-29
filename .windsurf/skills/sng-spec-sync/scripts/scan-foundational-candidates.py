#!/usr/bin/env python3
"""
scan-foundational-candidates.py

Deterministic scan to discover foundational document candidates for Mira's MD capability.

Replaces the LLM-driven directory traversal + frontmatter parse + H1 keyword classification
+ line-count thresholding described in references/04-map-docs.md §2-§4.

Output: JSON to stdout. The LLM consumes the result and presents it to the user.

Usage:
    python3 scan-foundational-candidates.py \
        --planning-artifacts <path> \
        --implementation-artifacts <path> \
        [--project-root <path>] \
        [--language en|es|...]

The script emits no chatter on stdout; only the JSON payload. Diagnostics go to stderr.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Iterable


# --- Keyword sets per language (extend here when adding new languages) ---
H1_KEYWORDS: dict[str, list[str]] = {
    "en": [
        "architecture", "requirements", "spec", "specification", "design",
        "system", "api", "data model", "domain", "guidelines",
    ],
    "es": [
        "arquitectura", "requisitos", "especificacion", "especificación",
        "diseno", "diseño", "sistema", "modelo de datos", "dominio",
        "directrices", "lineamientos",
    ],
}

# Frontmatter `type:` values that mark a doc as foundational
FOUNDATIONAL_TYPES = {"spec", "architecture", "prd", "design", "api"}

# Filename patterns that disqualify a file from "discovered" classification
NON_FOUNDATIONAL_NAME_PATTERNS = [
    re.compile(r"(^|[/_-])story[/_-]", re.IGNORECASE),
    re.compile(r"(^|[/_-])retro", re.IGNORECASE),
    re.compile(r"changelog", re.IGNORECASE),
    re.compile(r"deferred[-_]work", re.IGNORECASE),
    re.compile(r"sprint[-_]status", re.IGNORECASE),
    re.compile(r"lessons[-_]learned", re.IGNORECASE),
]

EXCLUDED_DIR_PARTS = {
    "node_modules", ".git", ".claude", ".windsurf", ".bmad",
    "spec-sync",  # never re-include Mira's own outputs
}

# Convention patterns: filenames that map to canonical foundational doc types
CONVENTION_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^prd[\w.-]*\.md$", re.IGNORECASE), "prd"),
    (re.compile(r"^project[-_]context\.md$", re.IGNORECASE), "project-context"),
    (re.compile(r"^arch(itecture)?[\w.-]*\.md$", re.IGNORECASE), "architecture"),
    (re.compile(r"^design[-_]system[\w.-]*\.md$", re.IGNORECASE), "design"),
]

MIN_LINES_DISCOVERY = 30
MIN_LINES_KEYWORD_PROMOTION = 100


@dataclass
class DocEntry:
    path: str
    type: str  # canonical type or "" if unknown
    lines: int
    h1: str = ""
    reason: str = ""  # why classified as foundational
    frontmatter_type: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ScanResult:
    convention: list[DocEntry] = field(default_factory=list)
    discovered: list[DocEntry] = field(default_factory=list)
    adr_path: str = ""
    adr_count: int = 0
    adr_status: str = ""  # "found" | "not-yet-created"
    excluded_count: int = 0
    scanned_count: int = 0


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--planning-artifacts", required=True, type=Path)
    p.add_argument("--implementation-artifacts", required=True, type=Path)
    p.add_argument("--project-root", type=Path, default=Path.cwd())
    p.add_argument("--language", default="en", help="Language code for H1 keyword set (en, es, ...)")
    return p.parse_args()


def is_excluded_dir(path: Path, implementation_artifacts: Path) -> bool:
    parts = set(path.parts)
    if EXCLUDED_DIR_PARTS & parts:
        return True
    try:
        path.relative_to(implementation_artifacts)
        return True
    except ValueError:
        return False


def read_head(path: Path, max_bytes: int = 4096) -> str:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as f:
            return f.read(max_bytes)
    except OSError:
        return ""


def count_lines(path: Path) -> int:
    try:
        with path.open("rb") as f:
            return sum(1 for _ in f)
    except OSError:
        return 0


_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_TYPE_FIELD_RE = re.compile(r"^type\s*:\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE)
_H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)


def extract_frontmatter_type(head: str) -> str:
    m = _FRONTMATTER_RE.match(head)
    if not m:
        return ""
    body = m.group(1)
    t = _TYPE_FIELD_RE.search(body)
    return t.group(1).strip().strip('"').strip("'").lower() if t else ""


def extract_first_h1(head: str) -> str:
    body = head
    m = _FRONTMATTER_RE.match(head)
    if m:
        body = head[m.end():]
    h1 = _H1_RE.search(body)
    return h1.group(1).strip() if h1 else ""


def keyword_match(h1: str, language: str) -> str:
    if not h1:
        return ""
    haystack = h1.lower()
    keywords = H1_KEYWORDS.get(language, [])
    if language not in H1_KEYWORDS:
        # Fall back to combined English + Spanish if unknown language
        keywords = H1_KEYWORDS["en"] + H1_KEYWORDS["es"]
    for kw in keywords:
        if kw in haystack:
            return kw
    return ""


def looks_like_non_foundational_name(path: Path) -> bool:
    s = str(path).replace(os.sep, "/")
    return any(p.search(s) for p in NON_FOUNDATIONAL_NAME_PATTERNS)


def classify_convention(path: Path) -> str:
    name = path.name
    for pattern, doc_type in CONVENTION_PATTERNS:
        if pattern.match(name):
            return doc_type
    return ""


def walk_md_files(root: Path, implementation_artifacts: Path) -> Iterable[Path]:
    for dirpath, dirnames, filenames in os.walk(root):
        dp = Path(dirpath)
        # Prune excluded dirs in-place so os.walk skips them
        dirnames[:] = [
            d for d in dirnames
            if d not in EXCLUDED_DIR_PARTS
        ]
        if is_excluded_dir(dp, implementation_artifacts):
            dirnames[:] = []
            continue
        for fn in filenames:
            if fn.lower().endswith(".md"):
                yield dp / fn


def find_adr_directory(planning_artifacts: Path, project_root: Path) -> tuple[str, int, str]:
    candidates = [
        planning_artifacts / "adrs",
        project_root / "adrs",
        project_root / "docs" / "adrs",
    ]
    for c in candidates:
        if c.is_dir():
            count = sum(
                1 for f in c.iterdir()
                if f.is_file() and f.name.lower().endswith(".md") and re.match(r"^adr[-_]", f.name, re.IGNORECASE)
            )
            return str(c), count, "found"
    return str(planning_artifacts / "adrs"), 0, "not-yet-created"


def scan(args: argparse.Namespace) -> ScanResult:
    result = ScanResult()
    seen: set[Path] = set()

    convention_roots = [
        args.planning_artifacts,
        args.project_root / "docs",
    ]

    for root in convention_roots:
        if not root.exists():
            continue
        for path in walk_md_files(root, args.implementation_artifacts):
            if path in seen:
                continue
            doc_type = classify_convention(path)
            if not doc_type:
                continue
            seen.add(path)
            head = read_head(path)
            entry = DocEntry(
                path=str(path),
                type=doc_type,
                lines=count_lines(path),
                h1=extract_first_h1(head),
                frontmatter_type=extract_frontmatter_type(head),
                reason="convention",
            )
            result.convention.append(entry)

    for path in walk_md_files(args.project_root, args.implementation_artifacts):
        result.scanned_count += 1
        if path in seen:
            continue
        if looks_like_non_foundational_name(path):
            result.excluded_count += 1
            continue
        lines = count_lines(path)
        if lines < MIN_LINES_DISCOVERY:
            result.excluded_count += 1
            continue
        head = read_head(path)
        fm_type = extract_frontmatter_type(head)
        h1 = extract_first_h1(head)
        h1_kw = keyword_match(h1, args.language)
        is_foundational = False
        reason = ""
        if fm_type in FOUNDATIONAL_TYPES:
            is_foundational = True
            reason = f"frontmatter type: {fm_type}"
        elif h1_kw and lines > MIN_LINES_KEYWORD_PROMOTION:
            is_foundational = True
            reason = f"h1 keyword: {h1_kw}"
        if not is_foundational:
            continue
        seen.add(path)
        result.discovered.append(DocEntry(
            path=str(path),
            type=fm_type if fm_type in FOUNDATIONAL_TYPES else (h1_kw or "unknown"),
            lines=lines,
            h1=h1,
            frontmatter_type=fm_type,
            reason=reason,
        ))

    adr_path, adr_count, adr_status = find_adr_directory(args.planning_artifacts, args.project_root)
    result.adr_path = adr_path
    result.adr_count = adr_count
    result.adr_status = adr_status
    return result


def main() -> int:
    args = parse_args()
    if not args.planning_artifacts.exists():
        print(json.dumps({"error": f"planning_artifacts not found: {args.planning_artifacts}"}), file=sys.stderr)
        return 2
    result = scan(args)
    payload = {
        "convention": [e.to_dict() for e in result.convention],
        "discovered": [e.to_dict() for e in result.discovered],
        "adr": {
            "path": result.adr_path,
            "count": result.adr_count,
            "status": result.adr_status,
        },
        "stats": {
            "scanned": result.scanned_count,
            "excluded": result.excluded_count,
        },
        "language": args.language,
    }
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
