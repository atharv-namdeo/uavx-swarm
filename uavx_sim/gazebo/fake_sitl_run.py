"""Smoke test of the Gazebo bridge (swarm_client.py) WITHOUT Gazebo or ArduPilot.

A fake pymavlink (gazebo/fake_sitl/pymavlink) flies eight kinematic ArduCopters from the
organisers' pads, at FAKE_RATE x real time. swarm_client.py runs unchanged against them:
arming, take-off, guided setpoints from the same planner and separation rules, scripted
faults (--faults), landing on the pads. No camera, so no markers: this checks the flight
and fault plumbing, not detection. Pass = the client ends "done", every searcher launched,
no traceback.

    python3 gazebo/fake_sitl_run.py --duration 400 --rate 8
"""
import argparse, json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

ap = argparse.ArgumentParser()
ap.add_argument("--duration", type=float, default=400.0, help="search duration (sim s)")
ap.add_argument("--rate", type=float, default=8.0, help="sim seconds per wall second")
ap.add_argument("--n", type=int, default=8)
ap.add_argument("--script", default=None, help="JSON [[t, kind, arg], ...]; default: one hard failure + a GCS blackout")
ap.add_argument("--timeout", type=float, default=1200.0, help="wall seconds")
a = ap.parse_args()

tmp = tempfile.mkdtemp(prefix="fake_sitl_")
vehicles = []
for i in range(a.n):
    x, y = -606.0 - 6.0 * (i // 6), -15.0 + 6.0 * (i % 6)      # organisers' apron, rows of 6
    vehicles.append({"name": f"uav{i + 1}", "sysid": i + 1, "spawn": {"enu": [x, y, 0.0]},
                     "endpoints": {"mavlink": f"udp:127.0.0.1:{14650 + 10 * i}"},
                     "capabilities": {"sensors": []}})
man = os.path.join(tmp, "manifest.json")
json.dump({"vehicles": vehicles}, open(man, "w"))
script = a.script
if script is None:
    script = os.path.join(tmp, "script.json")
    json.dump([[120.0, "fail", "hard random"], [200.0, "gcs_blackout", 40.0]], open(script, "w"))

env = dict(os.environ, FAKE_MANIFEST=man, FAKE_RATE=str(a.rate),
           PYTHONPATH=os.path.join(HERE, "fake_sitl") + os.pathsep + os.environ.get("PYTHONPATH", ""))
cmd = [sys.executable, os.path.join(HERE, "swarm_client.py"), "--manifest", man, "--no-camera",
       "--panel-port", "0", "--duration", str(a.duration), "--script", script]
t0 = time.time()
p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=a.timeout)
out = p.stdout + p.stderr
lines = out.splitlines()
done = [l for l in lines if l.startswith("done:")]
last = [l for l in lines if l.startswith("[t=")]
tb = "Traceback" in out
open(os.path.join(tmp, "client.log"), "w").write(out)
for l in lines:                       # keep the repo clean: move the client's run folder into tmp
    if " -> " in l and "gazebo_runs" in l:
        d = l.rsplit(" -> ", 1)[1].strip()
        if os.path.isdir(d):
            import shutil
            shutil.move(d, os.path.join(tmp, "run"))
        break
print("\n".join(l for l in lines if any(k in l for k in ("FAULT", "presumed", "WATCHDOG", "ARM FAILED", "done:", "Error"))))
print("\n".join(last[-2:]))
print(f"wall {time.time() - t0:.0f} s; exit {p.returncode}; done line: {bool(done)}; traceback: {tb}; log {tmp}/client.log")
if tb:
    print(out[out.index("Traceback"):][:3000])
# every searcher must get off the apron (2 Dec: a fence-safe setpoint bug kept UAV1 hovering over its pad, so the
# apron was never free and nobody else launched; the old check still passed)
import re
launched = {m.group(1) for m in re.finditer(r"UAV(\d+): launching for SEARCH", out)}
need = min(a.n - 1, 7, max(2, int(a.duration // 45)))   # launches are ~30-40 s apart (one apron)
print(f"UAVs launched to search: {len(launched)} (need {need})")
ok = p.returncode == 0 and bool(done) and not tb and len(launched) >= need
print("FAKE_SITL", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
