"""Compare Stage 2 search strategies over seeds (always the Stage 2 profile).

    python tools/search_eval.py                      # default grid
    python tools/search_eval.py --seeds 5 --gcs south,centre
    python tools/search_eval.py --one                # one configuration from the environment

Each configuration runs in its own process because the profile is read from
environment variables at import time:
    UAVX_SEARCH=lanes|arm   UAVX_N=<fleet size>   UAVX_SPACING=<arm spacing m>
    UAVX_RELAYS=<k>         UAVX_DURATION=<s>     UAVX_GCS=south|centre

Columns: found = targets detected of all targets; <=10s = reports that reached
the GCS within 10 s of the detection (of all targets); s2d = mean seconds from a
target appearing to its first detection; d2g = mean seconds from detection to
the GCS; cover = share of the area ever covered by a camera footprint;
sep/col = minimum separation and collision count (safety).
"""

import argparse
import itertools
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def one(seeds):
    os.environ["UAVX_PROFILE"] = "stage2"
    sys.path.insert(0, os.path.join(ROOT, "controllers", "swarm_supervisor"))
    from uavx import config as C          # noqa: E402
    from uavx.sim import SwarmSim         # noqa: E402
    rows = []
    for seed in range(seeds):
        sim = SwarmSim(seed=seed, log=lambda m: None)
        while not sim.done:
            sim.step()
        r = sim.results()
        s = r["search"]
        rows.append({
            "found": s["detected"], "targets": s["targets"],
            "within10": s["reported_within_10s"],
            "s2d": s["spawn_to_detect_s"]["mean"], "s2d_max": s["spawn_to_detect_s"]["max"],
            "d2g": s["detect_to_gcs_s"]["mean"], "d2g_max": s["detect_to_gcs_s"]["max"],
            "cover": s["coverage"]["area_covered_pct"], "age": s["coverage"]["mean_age_s"],
            "sep": r["safety"]["min_separation_m"], "col": r["safety"]["collision_proxy_episodes"],
            "depl": r["safety"]["battery_depletions"], "ops": r["constraints"]["operational_success"],
        })
    mean = lambda k: (round(sum(x[k] for x in rows if x[k] is not None) /
                            max(1, sum(1 for x in rows if x[k] is not None)), 1))
    out = {"found": mean("found"), "targets": rows[0]["targets"], "within10": mean("within10"),
           "s2d": mean("s2d"), "s2d_max": max(x["s2d_max"] or 0 for x in rows),
           "d2g": mean("d2g"), "d2g_max": max(x["d2g_max"] or 0 for x in rows),
           "cover": mean("cover"), "sep": min(x["sep"] for x in rows),
           "col": sum(x["col"] for x in rows), "depl": sum(x["depl"] for x in rows),
           "ops": sum(1 for x in rows if x["ops"]), "seeds": seeds}
    print("RESULT " + json.dumps(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--one", action="store_true")
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--modes", default="lanes,arm")
    ap.add_argument("--n", default="5,6,7")
    ap.add_argument("--spacing", default="80,92")
    ap.add_argument("--gcs", default="south")
    ap.add_argument("--duration", default="900")
    args = ap.parse_args()
    if args.one:
        one(args.seeds)
        return
    print(f"{'mode':6} {'gcs':6} {'N':>2} {'spc':>4} {'dur':>5} | {'found':>9} {'<=10s':>6} {'s2d':>6} "
          f"{'d2g':>5} {'d2g max':>7} {'cover%':>6} | {'sep':>4} {'col':>3} {'depl':>4} {'ok':>5}")
    for mode, gcs, n, spc, dur in itertools.product(args.modes.split(","), args.gcs.split(","),
                                                    args.n.split(","), args.spacing.split(","),
                                                    args.duration.split(",")):
        if mode == "lanes" and spc != args.spacing.split(",")[0]:
            continue                                  # spacing only matters for the arm
        env = dict(os.environ, UAVX_SEARCH=mode, UAVX_N=n, UAVX_SPACING=spc, UAVX_GCS=gcs,
                   UAVX_DURATION=dur)
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--one", "--seeds",
                            str(args.seeds)], env=env, capture_output=True, text=True)
        line = next((l for l in p.stdout.splitlines() if l.startswith("RESULT ")), None)
        if line is None:
            print(f"{mode:6} {gcs:6} {n:>2} {spc:>4} {dur:>5} | FAILED: {p.stderr.strip()[-200:]}")
            continue
        r = json.loads(line[7:])
        print(f"{mode:6} {gcs:6} {n:>2} {spc if mode == 'arm' else '-':>4} {dur:>5} | "
              f"{r['found']:>4}/{r['targets']:<4} {r['within10']:>6} {r['s2d']:>6} {r['d2g']:>5} "
              f"{r['d2g_max']:>7} {r['cover']:>6} | {r['sep']:>4} {r['col']:>3} {r['depl']:>4} "
              f"{r['ops']}/{r['seeds']}")


if __name__ == "__main__":
    main()
