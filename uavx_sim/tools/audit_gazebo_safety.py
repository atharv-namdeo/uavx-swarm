#!/usr/bin/env python3
"""Fail-closed audit for an organiser-world Gazebo results.json."""
from __future__ import annotations
import argparse
import json
import math
import re
import sys
from pathlib import Path

def read_r_safe(path: Path) -> float:
    match = re.search(r"^\s*R_SAFE\s*:\s*([0-9]+(?:\.[0-9]+)?)",
                      path.read_text(encoding="utf-8"), re.MULTILINE)
    if not match:
        raise ValueError(f"R_SAFE not found in {path}")
    return float(match.group(1))

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--params", type=Path,
                        default=Path(__file__).resolve().parents[1] / "params.yaml")
    parser.add_argument("--r-safe", type=float, default=None)
    parser.add_argument("--min-battery", type=float, default=10.0,
                        help="Team ACE minimum landing reserve percentage (default: 10)")
    args = parser.parse_args()
    try:
        res = json.loads(args.results.read_text(encoding="utf-8"))
        r_safe = args.r_safe if args.r_safe is not None else read_r_safe(args.params)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    mission, safety = res.get("mission") or {}, res.get("safety") or {}
    checks = []
    total, delivered = mission.get("pois_total"), mission.get("pois_delivered")
    checks.append(("all_sites_reported",
                   isinstance(total, (int, float)) and total > 0 and delivered == total,
                   f"reported {delivered}/{total} sites"))
    landed = mission.get("fleet_landed_at_s_observer")
    checks.append(("surviving_fleet_landed", landed is not None,
                   f"observer landing time: {landed}"))
    sep = safety.get("min_separation_m")
    checks.append(("R_SAFE_separation",
                   isinstance(sep, (int, float)) and math.isfinite(sep) and sep + 1e-6 >= r_safe,
                   f"minimum separation: {sep} m; required >= {r_safe:.2f} m"))
    collisions = safety.get("collision_proxy_episodes")
    checks.append(("no_collision_proxy", isinstance(collisions, (int, float)) and collisions == 0,
                   f"collision proxy episodes: {collisions}"))
    geofence = safety.get("geofence_violations")
    checks.append(("no_geofence_violations", isinstance(geofence, (int, float)) and geofence == 0,
                   f"geofence violations: {geofence}"))
    depleted = safety.get("battery_depletions")
    checks.append(("no_battery_depletion", isinstance(depleted, (int, float)) and depleted == 0,
                   f"battery depletions: {depleted}"))
    min_air = safety.get("min_airborne_battery_pct")
    checks.append(("airborne_battery_margin",
                   isinstance(min_air, (int, float)) and min_air + 1e-6 >= args.min_battery,
                   f"minimum airborne battery: {min_air}%; required >= {args.min_battery:.1f}%"))
    landings = safety.get("landings") or []
    values = [x.get("battery_pct") for x in landings if isinstance(x, dict)]
    valid = bool(values) and all(isinstance(v, (int, float)) and v + 1e-6 >= args.min_battery
                                 for v in values)
    lowest = min((v for v in values if isinstance(v, (int, float))), default=None)
    checks.append(("landing_reserve", valid,
                   f"lowest recorded landing battery: {lowest}%; required >= {args.min_battery:.1f}%"))

    print(f"UAV-X Gazebo audit | R_SAFE={r_safe:.2f} m | landing reserve={args.min_battery:.1f}%")
    for name, passed, detail in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    failed = [name for name, passed, _ in checks if not passed]
    if failed:
        print(f"\nSAFETY AUDIT FAILED: {', '.join(failed)}")
        return 1
    print("\nSAFETY AUDIT PASSED")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
