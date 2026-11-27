"""Full-stat comparison of the Stage 2 variants over seeds (one process per variant).

    python tools/version_stats.py            # prints a markdown table
Variants are selected through the UAVX_* environment variables (see search_eval.py).
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARIANTS = [
    ("Amith's Stage 2", dict(UAVX_SEARCH="lanes", UAVX_N="5", UAVX_HFOV="60", UAVX_BASEALT="30", UAVX_GCS="south")),
    ("Azlaan's Stage 2, lanes (GCS south)", dict(UAVX_SEARCH="lanes", UAVX_GCS="south")),
    ("Azlaan's Stage 2, chain (GCS south)", dict(UAVX_SEARCH="arm", UAVX_GCS="south")),
    ("Azlaan's Stage 2, chain (GCS centre)", dict(UAVX_SEARCH="arm", UAVX_GCS="centre")),
]


def one():
    os.environ["UAVX_PROFILE"] = "stage2"
    sys.path.insert(0, os.path.join(ROOT, "controllers", "swarm_supervisor"))
    from uavx import config as C          # noqa: E402
    from uavx.sim import SwarmSim         # noqa: E402
    rows = []
    for seed in range(5):
        sim = SwarmSim(seed=seed, log=lambda m: None)
        while not sim.done:
            sim.step()
        r = sim.results(); s = r["search"]; c = r["communication"]; sf = r["safety"]
        td = s["targets_detail"]
        s2g = [v["reported_s"] - v["spawn_s"] for v in td.values() if v["reported_s"] is not None]
        rows.append(dict(found=s["detected"], w10=s["reported_within_10s"], s2d=s["spawn_to_detect_s"]["mean"],
                         s2dm=s["spawn_to_detect_s"]["max"], d2g=s["detect_to_gcs_s"]["mean"],
                         d2gm=s["detect_to_gcs_s"]["max"], s2g=sum(s2g) / len(s2g) if s2g else None,
                         cover=s["coverage"]["area_covered_pct"], conn=c["connectivity_pct"],
                         hb=c["classes"]["hb"]["pdr_cohort_pct"], sep=sf["min_separation_m"],
                         near=sf["near_miss_episodes"], col=sf["collision_proxy_episodes"],
                         ops=r["constraints"]["operational_success"]))
    mean = lambda k: round(sum(x[k] for x in rows if x[k] is not None) / max(1, sum(1 for x in rows if x[k] is not None)), 1)
    print("RESULT " + json.dumps(dict(
        strategy=C.SEARCH_MODE, n=C.NUM_UAVS, found=mean("found"), w10=mean("w10"), s2d=mean("s2d"),
        s2dm=max(x["s2dm"] or 0 for x in rows), d2g=mean("d2g"), d2gm=max(x["d2gm"] or 0 for x in rows),
        s2g=mean("s2g"), cover=mean("cover"), conn=mean("conn"), hb=mean("hb"), sep=min(x["sep"] for x in rows),
        near=sum(x["near"] for x in rows), col=sum(x["col"] for x in rows), ops=sum(x["ops"] for x in rows))))


def main():
    if "--one" in sys.argv:
        one()
        return
    out = []
    for name, env in VARIANTS:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--one"],
                           env=dict(os.environ, **env), capture_output=True, text=True)
        line = next((l for l in p.stdout.splitlines() if l.startswith("RESULT ")), None)
        out.append((name, json.loads(line[7:]) if line else None))
    rows = [("Strategy / UAVs", lambda r: f"{r['strategy']} / {r['n']}"),
            ("Targets found (of 8)", lambda r: r["found"]),
            ("Reports within 10 s (of 8)", lambda r: r["w10"]),
            ("Avg spawn to detect (s)", lambda r: f"{r['s2d']} (max {r['s2dm']})"),
            ("Avg detect to GCS (s)", lambda r: f"{r['d2g']} (max {r['d2gm']})"),
            ("Avg spawn to GCS (s)", lambda r: r["s2g"]),
            ("Area covered (%)", lambda r: r["cover"]),
            ("Connectivity (%)", lambda r: r["conn"]),
            ("Heartbeat delivery (%)", lambda r: r["hb"]),
            ("Min separation (m)", lambda r: r["sep"]),
            ("Near misses / collisions", lambda r: f"{r['near']} / {r['col']}"),
            ("Internal constraints met (of 5)", lambda r: r["ops"])]
    print("| | " + " | ".join(n for n, _ in out) + " |")
    print("|---|" + "---|" * len(out))
    for label, f in rows:
        print(f"| {label} | " + " | ".join(str(f(r)) if r else "failed" for _, r in out) + " |")


if __name__ == "__main__":
    main()
