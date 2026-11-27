"""Single-drone flight test in the organisers' uavsim (run inside the container).

    python3 /ace/gazebo/fly_test.py [--alt 22] [--hop 60]

Arm in GUIDED, take off, point the camera down, fly `hop` metres east of the pad
into the open ground in front of the forest, come back over the pad and land.
Prints position against sim time (autopilot clock), so the real-time factor shows too.
"""

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mav import Drone   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--alt", type=float, default=22.0)
ap.add_argument("--hop", type=float, default=60.0)
ap.add_argument("--drone", type=int, default=0)
a = ap.parse_args()

man = json.load(open("/tmp/uavsim/rescue/manifest.json"))
v = man["vehicles"][a.drone]
d = Drone(v)
sx, sy, _ = d.spawn
print(f"{d.name} sysid {d.sysid} on {d.url}, spawn ENU ({sx:.1f}, {sy:.1f})")
while d.pos is None:
    time.sleep(0.2)
print(f"telemetry pos ENU ({d.pos[0]:.1f}, {d.pos[1]:.1f}, {d.pos[2]:.1f})  mode {d.mode}")


def wait(cond, what, timeout=600):
    t0, s0 = time.time(), d.t_boot
    while not cond():
        if time.time() - t0 > timeout:
            print(f"TIMEOUT waiting for {what}; last statustext: {d.statustext[-5:]}")
            sys.exit(1)
        time.sleep(0.2)
    wall, sim = time.time() - t0, d.t_boot - s0
    print(f"  {what}: {sim:.1f} s sim / {wall:.1f} s wall (RTF {sim / max(wall, 1e-3):.2f})  "
          f"pos ({d.pos[0]:.1f}, {d.pos[1]:.1f}, {d.pos[2]:.1f})")


d.set_param("WPNAV_SPEED", 1000)        # 10 m/s horizontal in GUIDED (cm/s)
print("arming ...")
if not d.arm():
    print("ARM FAILED:", d.statustext[-8:])
    sys.exit(1)
print("armed; take-off to", a.alt)
d.takeoff(a.alt)
wait(lambda: d.pos[2] > a.alt - 1.0, "climbed")
d.gimbal_down()
d.set_speed(10.0)
tx, ty = sx + a.hop, sy
d.goto_enu(tx, ty, a.alt)
wait(lambda: d.dist_to(tx, ty) < 2.0, f"reached ({tx:.0f}, {ty:.0f})")
print("attitude (roll, pitch, yaw) rad:", tuple(round(x, 3) for x in d.att))
d.goto_enu(sx, sy, a.alt)
wait(lambda: d.dist_to(sx, sy) < 1.0, "back over the pad")
d.land_here()
wait(lambda: not d.armed, "landed and disarmed")
print(f"final pos ({d.pos[0]:.2f}, {d.pos[1]:.2f}, {d.pos[2]:.2f}), pad error "
      f"{d.dist_to(sx, sy):.2f} m")
d.close()
