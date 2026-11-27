"""Organiser-world benchmark (UAVX_WORLD=organiser): 10 random targets, GCS at x=-365.
    UAVX_RCOMM=50|100 UAVX_N=6 UAVX_SEARCH=lanes|arm|auto python tools/org_bench.py"""
import os, sys
os.environ["UAVX_PROFILE"] = "stage2"
os.environ.setdefault("UAVX_WORLD", "organiser")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "controllers", "swarm_supervisor"))
from uavx import config as C          # noqa: E402
from uavx.sim import SwarmSim         # noqa: E402

res = []
for seed in range(5):
    sim = SwarmSim(seed=seed, log=lambda m: None)
    while not sim.done:
        sim.step()
    r = sim.results(); s = r["search"]; td = s["targets_detail"]
    g = [v["reported_s"] - v["spawn_s"] for v in td.values() if v["reported_s"] is not None]
    res.append((s["detected"], s["reported_within_10s"], s["spawn_to_detect_s"]["mean"], s["detect_to_gcs_s"]["mean"],
                sum(g) / len(g) if g else None, s["coverage"]["area_covered_pct"], r["safety"]["min_separation_m"],
                r["safety"]["collision_proxy_episodes"], r["communication"]["connectivity_pct"], r["sim_time_s"]))
mean = lambda i: round(sum(x[i] for x in res if x[i] is not None) / max(1, sum(1 for x in res if x[i] is not None)), 1)
print(f"{C.SEARCH_MODE:5} N={C.NUM_UAVS:2} R_COMM={C.COMM_RANGE:>4.0f} | found {mean(0)}/{len(sim.search)}  <=10s {mean(1)} | "
      f"s2d {mean(2):>6} d2g {mean(3):>5} spawn->GCS {mean(4):>6} | cover {mean(5)}% conn {mean(8)}% "
      f"minsep {min(x[6] for x in res)} col {sum(x[7] for x in res)} end {mean(9)}s")
