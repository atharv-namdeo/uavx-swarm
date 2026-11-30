"""Organiser test categories, run in the organiser world (UAVX_WORLD=organiser).

    python tools/org_categories.py                 # every category, seeds 0-4
    python tools/org_categories.py --seeds 10 --only blackout,gcs_blackout
    UAVX_RCOMM=100 python tools/org_categories.py  # the 100 m radio case

The Stage 2 problem statement lists the hidden disturbances: UAV failures,
communication outages, packet loss and new emergency tasks, and requires that no
UAV runs out of charge or leaves the geofence. The organisers' params.yaml sets
R_SAFE (minimum inter-UAV distance), R_COMM and T_MAX_BATTERY, read at run time.
Every category below injects one of those disturbances (the last one all of
them) on top of the organisers' random site layout, and every run is checked
against the same pass rules:

  safe        no collision, no controller-caused separation below R_SAFE,
              no geofence violation, no battery depletion
  landed      every surviving UAV back on its pad at the end
  found       every site detected and reported to the GCS
  priority    every new high-priority region surveyed, imagery at the GCS
  recovered   category-specific (see CHECKS)

Results: results/org_categories.json (every run) and results/org_categories.md.
"""

import argparse
import json
import multiprocessing as mp
import os
import sys

os.environ["UAVX_PROFILE"] = "stage2"
os.environ.setdefault("UAVX_WORLD", "organiser")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "controllers", "swarm_supervisor"))

from uavx import agent as A               # noqa: E402
from uavx import config as C              # noqa: E402
from uavx.sim import SwarmSim             # noqa: E402

# (category, description, disturbance script)
CATEGORIES = [
    ("baseline", "no disturbance", []),
    ("uav_failure", "hard failure (motors + radio) of a searcher at 400 s",
     [(400.0, "fail", "hard random")]),
    ("double_failure", "two hard failures, 400 s and 700 s",
     [(400.0, "fail", "hard random"), (700.0, "fail", "hard random")]),
    ("failsafe_failure", "failure with the radio still up (EMERGENCY heard) at 500 s",
     [(500.0, "fail", "failsafe random")]),
    ("uav_radio_outage", "one UAV's radio down for 120 s at 600 s",
     [(600.0, "radio", 120.0)]),
    ("swarm_blackout", "every UAV radio down for 120 s at 600 s",
     [(600.0, "blackout", 120.0)]),
    ("gcs_blackout", "GCS radio down for 180 s at 600 s",
     [(600.0, "gcs_blackout", 180.0)]),
    ("packet_loss", "30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s",
     [(300.0, "ber", (0.3, 1200.0)), (900.0, "ber", (0.7, 120.0))]),
    ("battery_fault", "a UAV loses 40% charge at once at 600 s",
     [(600.0, "battery_sag", 40.0)]),
    ("combined", "all of the above in one run",
     [(300.0, "ber", (0.3, 1200.0)), (400.0, "fail", "hard random"),
      (600.0, "blackout", 120.0), (800.0, "gcs_blackout", 180.0), (1000.0, "battery_sag", 40.0),
      (1100.0, "radio", 120.0), (1400.0, "fail", "failsafe random")]),
]


def run(args):
    name, script, seed = args
    sim = SwarmSim(seed=seed, log=lambda m: None, script=[tuple(e) for e in script])
    while not sim.done:
        sim.step()
    r = sim.results()
    sf, s = r["safety"], r["search"]
    targets = sorted(sim.search)
    reported = sorted(p for p in sim.gcs.detections if p in sim.search)
    hp = {pid: p for pid, p in sim.gcs.pois.items() if p["prio"] > 1 and pid not in sim.search}
    hp_ok = all(p["delivered"] is not None for p in hp.values())
    hp_resp = [round(p["delivered"] - p["added"], 1) for p in hp.values() if p["delivered"] is not None]
    survivors = [u for u in sim.uavs if u.status != A.FAILED]
    landed = (r["end_reason"].startswith("mission complete")
              and all(u.status in (A.READY, A.SERVICE) for u in survivors))
    ctrl_eps = [e for e in sf.get("episodes", []) if e.get("cause") == "controller"] \
        if isinstance(sf.get("episodes"), list) else []
    safe = (sf["collision_proxy_episodes"] == 0 and sf["controller_caused_episodes"] == 0
            and sf["geofence_violations"] == 0 and sf["battery_depletions"] == 0)
    failed = [f["uav"] for f in sim.faults if f["type"] == "uav_failure"]
    presumed = {}
    for t, m in sim.events:
        if "re-dividing" in m:
            presumed.setdefault("first_redivide_s", round(t, 1))
    # every UAV the GCS lost contact with during a blackout is heard again afterwards
    heard_after = None
    bl = [f for f in sim.faults if f["type"] in ("swarm_blackout", "gcs_blackout")]
    if bl:
        end = max(f["t"] + f["duration"] for f in bl)
        live = [u.id for u in survivors]
        heard_after = all(sim.gcs.known.get(u, {}).get("last_seen", -1) > end for u in live)
    # silent (hard) failure -> its strips swept again by another UAV (shadow) / formally reassigned
    resweep, reassign = [], []
    for f in sim.faults:
        if f["type"] != "uav_failure" or not f.get("hard"):
            continue
        u, t0 = f["uav"], f["t"]
        sh = [t for t, m in sim.events if t >= t0 and m.startswith(f"GCS: UAV{u} ")
              and ("also sweeps" in m or "launched ahead" in m)]
        pl = [t for t, m in sim.events if t >= t0 and f"UAV{u} presumed lost" in m]
        reassign.append(round(pl[0] - t0, 1) if pl else None)
        resweep.append(round(min(sh + pl) - t0, 1) if (sh or pl) else None)
    rec = {
        "category": name, "seed": seed, "end": r["end_reason"], "sim_time_s": r["sim_time_s"],
        "targets": len(targets), "reported": len(reported),
        "missed": [p for p in targets if p not in reported],
        "spawn_to_gcs_mean_s": _mean([sim.gcs.detections[p]["t_rx"] - sim.search[p]["spawn"] for p in reported]),
        "detect_to_gcs_mean_s": s["detect_to_gcs_s"]["mean"],
        "send_to_gcs_mean_s": s["send_to_gcs_s"]["mean"],
        "within_10s_of_detect": s["reported_within_10s"],
        "within_10s_of_send": s["reported_within_10s_of_send"],
        "coverage_pct": s["coverage"]["area_covered_pct"],
        "connectivity_pct": r["communication"]["connectivity_pct"],
        "hb_pdr_pct": r["communication"]["classes"]["hb"].get("pdr_cohort_pct"),
        "min_separation_m": sf["min_separation_m"], "near_miss_episodes": sf["near_miss_episodes"],
        "controller_episodes": sf["controller_caused_episodes"], "collisions": sf["collision_proxy_episodes"],
        "geofence_violations": sf["geofence_violations"], "battery_depletions": sf["battery_depletions"],
        "min_airborne_battery_pct": sf["min_airborne_battery_pct"],
        "priority_regions": len(hp), "priority_response_s": hp_resp,
        "failed_uavs": failed, **presumed, "hard_fail_resweep_s": resweep, "hard_fail_reassign_s": reassign, "heard_after_blackout": heard_after,
        "apron_grants": len(sim.apron_grants),
        "apron_revokes": sum(1 for g in sim.apron_grants if g[2] == "revoke"),
        "battery_landings": sum(1 for _, m in sim.events if "cannot reach home" in m),
        "gossip_handovers": len(getattr(sim, "gossip_log", [])),
        "delivered_by_carrier": sum(1 for p, g in sim.gcs.detections.items() if p in sim.search
                                    and g.get("via") not in (None, g["uav"])),
        "presumed_on_evidence": sum(1 for _, m in sim.events if "presumed lost" in m and "without meeting" in m),
        "shadows": sum(1 for _, m in sim.events if "also sweeps its strips" in m),
        "pass": {"safe": safe, "landed": landed, "found": len(reported) == len(targets),
                 "priority": hp_ok, "recovered": heard_after if heard_after is not None else True},
    }
    rec["pass"]["all"] = all(rec["pass"].values())
    return rec


def _mean(v):
    return round(sum(v) / len(v), 1) if v else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--seed0", type=int, default=0, help="first seed (keep 0-9 for tuning, others unseen)")
    ap.add_argument("--only", default="")
    ap.add_argument("--tag", default="", help="suffix for the results files (variants side by side)")
    a = ap.parse_args()
    only = set(filter(None, a.only.split(",")))
    cats = [c for c in CATEGORIES if not only or c[0] in only]
    jobs = [(n, sc, seed) for n, _, sc in cats for seed in range(a.seed0, a.seed0 + a.seeds)]
    with mp.Pool(int(os.environ.get("UAVX_JOBS", max(1, os.cpu_count() - 1)))) as pool:
        out = pool.map(run, jobs)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    tag = (f"_r{int(C.COMM_RANGE)}" if C.COMM_RANGE != 50.0 else "") + (f"_{a.tag}" if a.tag else "")
    with open(os.path.join(ROOT, "results", f"org_categories{tag}.json"), "w") as f:
        json.dump({"config": {"R_COMM": C.COMM_RANGE, "R_SAFE": C.R_SAFE, "N": C.NUM_UAVS,
                              "T_MAX_BATTERY_min": round(100.0 / C.DRAIN_CRUISE / 60.0, 1),
                              "search_mode": C.SEARCH_MODE, "search_duration_s": C.SEARCH_DURATION},
                   "runs": out}, f, indent=1)
    lines = [f"# Organiser test categories (R_COMM {C.COMM_RANGE:.0f} m, R_SAFE {C.R_SAFE:.0f} m, "
             f"{C.NUM_UAVS} UAVs, {C.SEARCH_MODE}, {a.seeds} seeds)", "",
             "| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | "
             "Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n, desc, _ in cats:
        rs = [r for r in out if r["category"] == n]
        npass = sum(r["pass"]["all"] for r in rs)
        resp = [v for r in rs for v in r["priority_response_s"]]
        lines.append(
            f"| {n} | {desc} | **{npass}/{len(rs)}** | "
            f"{sum(r['reported'] for r in rs)}/{sum(r['targets'] for r in rs)} | "
            f"{_mean([r['spawn_to_gcs_mean_s'] for r in rs if r['spawn_to_gcs_mean_s'] is not None])} | "
            f"{min(r['min_separation_m'] for r in rs)} | "
            f"{sum(r['controller_episodes'] + r['collisions'] for r in rs)} | "
            f"{sum(r['geofence_violations'] for r in rs)} / {sum(r['battery_depletions'] for r in rs)} | "
            f"{sum(r['pass']['landed'] for r in rs)}/{len(rs)} | "
            f"{_mean(resp) if resp else '-'} | "
            f"{_mean([r['connectivity_pct'] for r in rs])} | {_mean([r['hb_pdr_pct'] for r in rs if r['hb_pdr_pct'] is not None])} |")
    fails = [r for r in out if not r["pass"]["all"]]
    lines += ["", f"Failed runs: {len(fails)}"]
    for r in fails:
        why = [k for k, v in r["pass"].items() if not v and k != "all"]
        lines.append(f"- {r['category']} seed {r['seed']}: {', '.join(why)}"
                     + (f" (missed {r['missed']})" if r["missed"] else ""))
    md = "\n".join(lines) + "\n"
    with open(os.path.join(ROOT, "results", f"org_categories{tag}.md"), "w") as f:
        f.write(md)
    print(md)


if __name__ == "__main__":
    main()
