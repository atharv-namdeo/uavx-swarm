"""UAV-X mission-control showcase: live swarm + live Jetson Orin, one page.

    python tools/showcase/server.py [--jetson azlaansjetson@192.168.55.1] [--speed 8] [--port 8090]
    then open http://localhost:8090

Three live sources, nothing faked:
  * swarm   - our SwarmSim in the organisers' world (UAVX_WORLD=organiser), paced at --speed x
              sim time; drones, roles, batteries, comm tree, targets, events.
  * jetson  - `tegrastats` streamed over SSH (CPU per core, GPU, RAM, power rails, temperatures).
  * detector- tools/jetson/live_worker.py on the Jetson: the real onboard detector timing itself on
              recorded Gazebo camera frames, with its evidence crops.
If the Jetson is unreachable the page says OFFLINE and keeps showing the swarm.
"""

import argparse
import collections
import json
import math
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.environ.setdefault("UAVX_PROFILE", "stage2")
os.environ.setdefault("UAVX_WORLD", "organiser")
os.environ.setdefault("UAVX_SHADOW", "300")
os.environ.setdefault("UAVX_SHADOWMAX", "500")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "controllers", "swarm_supervisor"))
from uavx import config as C            # noqa: E402
from uavx.sim import SwarmSim            # noqa: E402

FRAMES_NAME = "gazebo_frames_100" if os.path.isdir(os.path.join(ROOT, "results", "gazebo_frames_100")) else "gazebo_frames"
FRAMES = os.path.join(ROOT, "results", FRAMES_NAME)
LOCK = threading.Lock()
STATE = {"swarm": None, "jetson": {"online": False, "info": {}, "hist": [], "last": None},
         "det": {"online": False, "last": None, "hist": [], "crop": None, "n": 0, "hits": 0}}
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "ServerAliveInterval=3",
       "-o", "ServerAliveCountMax=2"]


# ------------------------------------------------------------------ swarm
def swarm_loop(speed, seed):
    while True:
        sim = SwarmSim(scenario=True, seed=seed, log=lambda m: None)
        trails = collections.defaultdict(lambda: collections.deque(maxlen=60))
        wall0, sim0, last_trail = time.time(), 0.0, -99.0
        while not sim.done:
            target = sim0 + (time.time() - wall0) * speed
            while sim.t < target and not sim.done:
                sim.step()
            if sim.t - last_trail >= 2.0:
                for u in sim.uavs:
                    trails[u.id].append((round(u.pos[0], 1), round(u.pos[1], 1)))
                last_trail = sim.t
            snap = snapshot(sim, trails, speed, seed)
            with LOCK:
                STATE["swarm"] = snap
            time.sleep(0.1)
        time.sleep(8)          # hold the final frame, then restart with the next seed
        seed += 1


def snapshot(sim, trails, speed, seed):
    roles = sim.roles()
    pos = sim.positions()
    up = [u for u in sim.uavs if u.status not in ("FAILED",) and u.radio_ok]
    links = []
    ids = [0] + [u.id for u in up]
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            pa, pb = pos[a], pos[b]
            d = math.dist(pa[:2], pb[:2])
            if d <= C.COMM_RANGE:
                links.append([a, b, round(d, 1)])
    dl = getattr(sim.gcs, "delivered_ids", set())
    delivered = set(dl() if callable(dl) else dl)
    tgts = []
    for tid, t in sim.search.items():
        if sim.t < t["spawn"]:
            continue
        tgts.append({"id": tid, "x": round(t["x"], 1), "y": round(t["y"], 1), "prio": t["prio"],
                     "found": t["t_detect"] is not None, "uav": t["uav"],
                     "err": None if t["err"] is None else round(t["err"], 2),
                     "delivered": tid in delivered})
    ax0, ax1, ay0, ay1 = C.SEARCH_AREA
    cells = max(1, int((ax1 - ax0) / 10) * int((ay1 - ay0) / 10))
    cover = [[k[0], k[1], int((sim.t - v) // 60)] for k, v in sim.cover.items()]
    uavs = [{"id": u.id, "x": round(u.pos[0], 1), "y": round(u.pos[1], 1), "z": round(u.pos[2], 1),
             "bat": round(u.battery, 1), "status": u.status, "role": roles[u.id],
             "radio": u.radio_ok, "trail": list(trails[u.id])} for u in sim.uavs]
    return {"t": round(sim.t, 1), "speed": speed, "seed": seed, "done": sim.done,
            "area": C.SEARCH_AREA, "fence": C.GEOFENCE, "gcs": C.GCS_POS[:2], "rcomm": C.COMM_RANGE,
            "uavs": uavs, "links": links, "parent": {str(k): v for k, v in sim.net.parent.items()},
            "hops": {str(k): v for k, v in getattr(sim.net, "hops", {}).items()},
            "targets": tgts, "events": [[round(t, 1), m] for t, m in sim.events[-14:]],
            "cover": cover, "coverage": round(100.0 * len(cover) / cells, 1),
            "via": dict(sim.via_net), "n": len(sim.uavs)}


# ------------------------------------------------------------------ jetson stats
RX = {"ram": re.compile(r"RAM (\d+)/(\d+)MB"), "cpu": re.compile(r"CPU \[([^\]]+)\]"),
      "gpu": re.compile(r"GR3D_FREQ (\d+)%"), "vin": re.compile(r"VDD_IN (\d+)mW"),
      "vcg": re.compile(r"VDD_CPU_GPU_CV (\d+)mW"), "vsoc": re.compile(r"VDD_SOC (\d+)mW"),
      "temp": re.compile(r"(\w+)@([\d.]+)C")}


def parse_tegra(line):
    o = {"ts": time.time()}
    m = RX["ram"].search(line)
    if m:
        o["ram"], o["ram_tot"] = int(m.group(1)), int(m.group(2))
    m = RX["cpu"].search(line)
    if m:
        cores = []
        for c in m.group(1).split(","):
            mm = re.match(r"(\d+)%@(\d+)", c.strip())
            cores.append([int(mm.group(1)), int(mm.group(2))] if mm else [0, 0])
        o["cores"] = cores
        o["cpu"] = round(sum(c[0] for c in cores) / max(1, len(cores)), 1)
    for k in ("gpu", "vin", "vcg", "vsoc"):
        m = RX[k].search(line)
        if m:
            o[k] = int(m.group(1))
    o["temps"] = {k: float(v) for k, v in RX["temp"].findall(line)}
    return o


def jetson_info(host):
    cmd = ("cat /proc/device-tree/model; echo; head -1 /etc/nv_tegra_release; "
           "dpkg-query -W -f='${Version}' nvidia-jetpack 2>/dev/null; echo; "
           "nvpmodel -q 2>/dev/null | head -1; uptime -p; hostname -I")
    try:
        out = subprocess.run(SSH + [host, cmd], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return {}
    lines = [l.strip().strip("\x00") for l in out.splitlines()]
    rel = re.search(r"R(\d+).*REVISION: ([\d.]+)", lines[1]) if len(lines) > 1 else None
    return {"model": lines[0] if lines else "", "l4t": f"R{rel.group(1)}.{rel.group(2)}" if rel else "",
            "jetpack": lines[2] if len(lines) > 2 else "", "power": lines[3].replace("NV Power Mode: ", "")
            if len(lines) > 3 else "", "uptime": lines[4] if len(lines) > 4 else "",
            "ip": lines[5].split()[0] if len(lines) > 5 and lines[5] else host.split("@")[-1]}


def tegra_loop(host):
    while True:
        info = jetson_info(host)
        with LOCK:
            STATE["jetson"]["info"] = info or STATE["jetson"]["info"]
        p = subprocess.Popen(SSH + [host, "tegrastats --interval 500"], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, text=True)
        for line in p.stdout:
            o = parse_tegra(line)
            with LOCK:
                j = STATE["jetson"]
                j["online"], j["last"] = True, o
                j["hist"].append(o)
                del j["hist"][:-240]
        with LOCK:
            STATE["jetson"]["online"] = False
        time.sleep(3)


def det_loop(host, hz):
    cmd = (f"cd ~/uavx/uavx_sim && PY=~/uavx/.venv-cuda/bin/python; [ -x $PY ] || PY=~/uavx/.venv/bin/python; exec $PY -u tools/jetson/live_worker.py "
           f"results/{FRAMES_NAME} --hz {hz}")
    while True:
        p = subprocess.Popen(SSH + [host, cmd], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        for line in p.stdout:
            try:
                o = json.loads(line)
            except ValueError:
                continue
            o["ts"] = time.time()
            crop = o.pop("crop", None)
            with LOCK:
                d = STATE["det"]
                d["online"], d["last"] = True, o
                d["n"] += 1
                d["hits"] += o["found"]
                if crop:
                    d["crop"] = crop
                d["hist"].append({k: o[k] for k in ("ts", "ms", "found", "alt", "err")})
                del d["hist"][:-300]
        with LOCK:
            STATE["det"]["online"] = False
        time.sleep(3)


# ------------------------------------------------------------------ http
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._send(200, open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")
        if path == "/state":
            with LOCK:
                now = time.time()
                j, d = STATE["jetson"], STATE["det"]
                body = {"swarm": STATE["swarm"],
                        "jetson": {"online": j["online"] and j["last"] and now - j["last"]["ts"] < 4,
                                   "info": j["info"], "last": j["last"], "hist": j["hist"][-240:]},
                        "det": {"online": d["online"] and d["last"] and now - d["last"]["ts"] < 4,
                                "last": d["last"], "hist": d["hist"][-300:], "crop": d["crop"],
                                "n": d["n"], "hits": d["hits"]}}
            return self._send(200, json.dumps(body).encode(), "application/json")
        if path.startswith("/frame/"):
            name = os.path.basename(path[7:])
            f = os.path.join(FRAMES, name)
            if name.endswith(".png") and os.path.isfile(f):
                return self._send(200, open(f, "rb").read(), "image/png")
        self._send(404, b"not found", "text/plain")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jetson", default="azlaansjetson@192.168.55.1")
    ap.add_argument("--speed", type=float, default=8.0, help="sim seconds per wall second")
    ap.add_argument("--seed", type=int, default=C.SEED)
    ap.add_argument("--hz", type=float, default=10.0, help="detector replay rate on the Jetson")
    ap.add_argument("--port", type=int, default=8090)
    a = ap.parse_args()
    threading.Thread(target=swarm_loop, args=(a.speed, a.seed), daemon=True).start()
    if a.jetson != "none":
        threading.Thread(target=tegra_loop, args=(a.jetson,), daemon=True).start()
        threading.Thread(target=det_loop, args=(a.jetson, a.hz), daemon=True).start()
    print(f"UAV-X mission control: http://localhost:{a.port}  (jetson {a.jetson}, {a.speed}x sim)")
    ThreadingHTTPServer(("0.0.0.0", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
