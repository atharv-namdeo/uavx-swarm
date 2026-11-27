import os, sys, statistics as st, math
os.environ["UAVX_PROFILE"] = "stage2"; os.environ.setdefault("UAVX_WORLD", "organiser")
sys.path.insert(0, "controllers/swarm_supervisor"); sys.path.insert(0, "tools")
import org_categories as O
from uavx.sim import SwarmSim
from uavx import config as C
rows = []
for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 3):
    sim = SwarmSim(seed=seed, log=lambda m: None, script=[])
    while not sim.done: sim.step()
    for pid, s in sim.search.items():
        g = sim.gcs.detections.get(pid)
        if not g: continue
        gx, gy, _ = C.GCS_POS
        rows.append((s["spawn"], g["t_detect"] - s["spawn"], g["t_rx"] - g["t_detect"], math.hypot(s["x"] - gx, s["y"] - gy) if "x" in s else None))
print("n", len(rows))
print("wait-to-detect mean", round(st.mean(r[1] for r in rows), 1), "carry mean", round(st.mean(r[2] for r in rows), 1))
for lo, hi in ((0, 1), (1, 600), (600, 1200), (1200, 1799), (1799, 1801)):
    sel = [r for r in rows if lo <= r[0] < hi]
    if sel: print(f"spawn {lo:>4}-{hi:<4}s n={len(sel):3d} detect {st.mean(r[1] for r in sel):6.1f}  carry {st.mean(r[2] for r in sel):5.1f}")
far = [r for r in rows if r[3] is not None]
if far:
    for lo, hi in ((0, 400), (400, 700), (700, 900), (900, 1300)):
        sel = [r for r in far if lo <= r[3] < hi]
        if sel: print(f"dist {lo:>4}-{hi:<4}m n={len(sel):3d} detect {st.mean(r[1] for r in sel):6.1f}  carry {st.mean(r[2] for r in sel):5.1f}")
