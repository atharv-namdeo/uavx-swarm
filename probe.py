import os, sys, math
os.environ["UAVX_PROFILE"] = "stage2"; os.environ.setdefault("UAVX_WORLD", "organiser")
sys.path.insert(0, "controllers/swarm_supervisor"); sys.path.insert(0, "tools")
import org_categories as O
from uavx.sim import SwarmSim
from uavx import agent as A, config as C
cat, seed = sys.argv[1], int(sys.argv[2]); ts = [float(x) for x in sys.argv[3:]]
script = [c for c in O.CATEGORIES if c[0] == cat][0][2]
sim = SwarmSim(seed=seed, log=lambda m: None, script=[tuple(e) for e in script])
g = sim.gcs
for T in ts:
    while sim.t < T and not sim.done: sim.step()
    print(f"--- t={sim.t:.1f} lane_of={dict(sorted(g.lane_of.items()))} shadow={getattr(g,'shadow_of',{})} responder={getattr(g,'responder',{})}")
    hp = {pid: p for pid, p in g.pois.items() if p['prio'] > 1}
    for pid, p in hp.items(): print("   HP", pid, "added", p["added"], "delivered", p["delivered"])
    for uid, k in sorted(g.known.items()):
        u = sim.uav(uid)
        need = None
        for pid, p in hp.items():
            if p["delivered"] is None: need = round(A.energy_for_slot(uid, k["pos"], (p["x"], p["y"]), C.BASE_ALT), 1)
        print(f"   UAV{uid} gcs:status={k['status']} lost={k['lost']} bat={k['battery']:.0f} need={need} task={g.tasks.get(uid)} | true:{u.status} bat={u.battery:.0f}")
