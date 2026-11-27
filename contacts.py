import os, sys, math, statistics as st
os.environ["UAVX_PROFILE"] = "stage2"; os.environ.setdefault("UAVX_WORLD", "organiser")
sys.path.insert(0, "controllers/swarm_supervisor")
from uavx.sim import SwarmSim
from uavx import agent as A, config as C
gaps_gcs, gaps_any = [], []
for seed in range(int(sys.argv[1])):
    sim = SwarmSim(seed=seed, log=lambda m: None, script=[])
    last_gcs, last_any = {}, {}
    nxt = 0.0
    while not sim.done and sim.t < C.SEARCH_DURATION:
        sim.step()
        if sim.t < nxt: continue
        nxt = sim.t + 2.0
        act = [u for u in sim.uavs if u.status == A.ACTIVE and u.task[0] == A.SEARCH]
        gx, gy, gz = C.GCS_POS
        for u in act:
            if math.dist(u.pos, (gx, gy, gz)) <= C.COMM_RANGE:
                for d, key in ((last_gcs, "g"), (last_any, "a")):
                    if u.id in d: (gaps_gcs if key == "g" else gaps_any).append(sim.t - d[u.id])
                    d[u.id] = sim.t
        for i in range(len(act)):
            for j in range(i + 1, len(act)):
                a, b = act[i], act[j]
                if math.dist(a.pos, b.pos) <= C.COMM_RANGE:
                    for u in (a, b):
                        if u.id in last_any and sim.t - last_any[u.id] > 2.5: gaps_any.append(sim.t - last_any[u.id])
                        last_any[u.id] = sim.t
q = lambda v, p: sorted(v)[int(p * (len(v) - 1))] if v else None
print("GCS-only contact gaps: n", len(gaps_gcs), "median", q(gaps_gcs, .5), "p90", q(gaps_gcs, .9), "max", max(gaps_gcs) if gaps_gcs else None)
print("GCS-or-neighbour gaps: n", len(gaps_any), "median", q(gaps_any, .5), "p90", q(gaps_any, .9), "max", max(gaps_any) if gaps_any else None)
