# /// script
# requires-python = ">=3.9"
# ///
#!/usr/bin/env python3
"""
score.py — Phase 3 Step 3.1: compute the zone-priority-weighted global score
and per-severity counts from vqa-session.json, persist them under the `score`
key, and print a human-readable breakdown.

Weighting:
  Each finding contributes severity_pts * zone_priority_factor.
  severity_pts:  CRÍTICO=20 · NOTABLE=8 · MENOR=3
  priority_factor: priority 1 → 1.5 · priority 2 → 1.2 · 3+ or unknown → 1.0
  GLOBAL_SCORE = max(0, round(100 − Σ weighted_pts))

Only IMPL_ERROR and DATA_MISMATCH findings count toward the score.

Levels:
  ≥ 85 high/Alta · ≥ 60 medium/Media · ≥ 35 low/Baja · < 35 broken/Rota

Usage:
  python3 skills/sng-visual-qa/scripts/score.py
"""
import argparse
import json
import os
import sys

SEV_PTS = {"CRÍTICO": 20, "CRITICO": 20, "NOTABLE": 8, "MENOR": 3}
COUNTABLE_CAUSES = {"IMPL_ERROR", "DATA_MISMATCH"}


def _factor(priority):
    if priority == 1:
        return 1.5
    if priority == 2:
        return 1.2
    return 1.0


def _level(score):
    if score >= 85:
        return "high", "Alta"
    if score >= 60:
        return "medium", "Media"
    if score >= 35:
        return "low", "Baja"
    return "broken", "Rota"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--session", default="sng-visual-qa-output/vqa-session.json")
    args = p.parse_args()

    if not os.path.exists(args.session):
        print("SCORE: session not found — using fallback 100 / Alta")
        return 0

    with open(args.session) as f:
        session = json.load(f)

    zone_priority = {}
    for z in session.get("manifest", {}).get("zones", []):
        name = (z.get("name") or "").strip()
        pri  = z.get("priority")
        if name and isinstance(pri, int):
            zone_priority[name] = pri

    raw_pts   = 0.0
    counts    = {"CRÍTICO": 0, "NOTABLE": 0, "MENOR": 0}
    breakdown = []

    for f in session.get("findings", []):
        cause = (f.get("cause") or "").strip()
        if cause not in COUNTABLE_CAUSES:
            continue
        sev_raw = (f.get("severity") or "").strip()
        pts = SEV_PTS.get(sev_raw)
        if pts is None:
            continue
        sev_key = "CRÍTICO" if sev_raw in ("CRÍTICO", "CRITICO") else sev_raw
        if sev_key in counts:
            counts[sev_key] += 1
        zone_full = (f.get("zone") or "").strip()
        zone_base = zone_full.split(">")[0].strip()
        pri = zone_priority.get(zone_base)
        fac = _factor(pri)
        weighted = pts * fac
        raw_pts += weighted
        breakdown.append({
            "id":           f.get("id", "?"),
            "zone":         zone_base,
            "severity":     sev_key,
            "base_pts":     pts,
            "priority":     pri,
            "factor":       fac,
            "weighted_pts": round(weighted, 1),
        })

    score = max(0, round(100 - raw_pts))
    level, label = _level(score)

    session["score"] = {
        "global":      score,
        "level":       level,
        "level_label": label,
        "counts":      counts,
        "raw_pts":     round(raw_pts, 1),
        "breakdown":   breakdown,
    }
    with open(args.session, "w") as outf:
        json.dump(session, outf, indent=2, ensure_ascii=False)

    print(f"GLOBAL_SCORE = {score}  ({label})  [class={level}]")
    print(f"  Counts: CRÍTICO={counts['CRÍTICO']}  NOTABLE={counts['NOTABLE']}  MENOR={counts['MENOR']}")
    print(f"  Raw weighted pts: {raw_pts:.1f}")
    for b in breakdown:
        pri = b["priority"] if b["priority"] is not None else "—"
        print(f"  {b['id']:9s} zone={b['zone']:24s} {b['severity']:8s} {b['base_pts']:2d} × {b['factor']:.1f} = {b['weighted_pts']:5.1f}  (priority={pri})")
    print("SESSION: score persisted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
