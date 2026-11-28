import os, sys
os.environ["UAVX_PROFILE"]="stage2"; os.environ.setdefault("UAVX_WORLD","organiser")
sys.path.insert(0,"controllers/swarm_supervisor"); sys.path.insert(0,"tools")
import org_categories as O
from uavx.sim import SwarmSim
cat, seed, uid, t0, t1, every = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
sc=[c for c in O.CATEGORIES if c[0]==cat][0][2]
sim=SwarmSim(seed=seed,log=lambda m:None,script=[tuple(e) for e in sc])
u=sim.uav(uid); nxt=t0
while not sim.done and sim.t < t1:
    sim.step()
    if sim.t>=nxt:
        nxt+=every; print(round(sim.t), [round(v) for v in u.pos], u.status, u.task, round(u.battery), getattr(u,'mule',None))
