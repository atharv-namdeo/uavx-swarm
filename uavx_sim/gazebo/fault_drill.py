"""Live fault drill against a running swarm_client (what an evaluator would do by hand).

    python3 /ace/gazebo/fault_drill.py [--panel http://localhost:8765]

1. panel: power UAV1 off                           (our operator panel)
2. OUTSIDE our software: force-disarm UAV2 in the air over its second MAVLink
   output (14651 + 10 i), like the organisers cutting a drone off
3. panel: swarm-wide radio blackout, 60 s
4. panel: new high-priority region
Times are sim seconds read from the panel. Fault 2 crashes a real ArduPilot drone.
"""

import argparse
import json
import time
import urllib.request

from pymavlink import mavutil

ap = argparse.ArgumentParser()
ap.add_argument("--panel", default="http://localhost:8765")
ap.add_argument("--manifest", default="/tmp/uavsim/rescue/manifest.json")
a = ap.parse_args()
man = json.load(open(a.manifest))


def state():
    return json.load(urllib.request.urlopen(a.panel + "/state", timeout=5))


def post(path, body):
    req = urllib.request.Request(a.panel + path, data=json.dumps(body).encode(), method="POST")
    urllib.request.urlopen(req, timeout=5).read()


def at(t_sim):
    while True:
        try:
            s = state()
            if s["t"] >= t_sim:
                return s
        except OSError:
            pass
        time.sleep(1.0)


def force_disarm(index):
    v = man["vehicles"][index]
    port = v["endpoints"]["extra_out"][0]
    m = mavutil.mavlink_connection("udp:" + port, source_system=251)
    m.wait_heartbeat(timeout=30)
    for _ in range(3):
        m.mav.command_long_send(v["sysid"], 1, mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0,
                                0, 21196, 0, 0, 0, 0, 0)     # 21196 = force, even in flight
        time.sleep(0.5)
    print(f"  force-disarmed {v['name']} via {port}")


s = at(150)
print(f"t={s['t']:.0f}: panel -> power off UAV1")
post("/off", {"uav": 1, "mode": "full"})
s = at(250)
print(f"t={s['t']:.0f}: OUTSIDE cut-off of UAV2 (force disarm in flight)")
force_disarm(1)
s = at(350)
print(f"t={s['t']:.0f}: panel -> swarm blackout 60 s")
post("/event", {"kind": "blackout", "duration": 60})
s = at(420)
print(f"t={s['t']:.0f}: panel -> new high-priority region")
post("/event", {"kind": "priority"})
s = at(10 ** 6) if False else state()
print("drill sent; UAV states:", [(u["id"], u["status"]) for u in s["uavs"]])
