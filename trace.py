import os, sys
os.environ["UAVX_PROFILE"] = "stage2"; os.environ.setdefault("UAVX_WORLD", "organiser")
sys.path.insert(0, "controllers/swarm_supervisor"); sys.path.insert(0, "tools")
import org_categories as O
from uavx.sim import SwarmSim
cat, seed = sys.argv[1], int(sys.argv[2]); pat = sys.argv[3:] 
script = [c for c in O.CATEGORIES if c[0] == cat][0][2]
sim = SwarmSim(seed=seed, log=lambda m: None, script=[tuple(e) for e in script])
while not sim.done: sim.step()
for t, m in sim.events:
    if not pat or any(p in m for p in pat): print(f"{t:7.1f} {m}")
