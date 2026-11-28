"""Live detector loop for the showcase UI (runs ON the Jetson).

    python tools/jetson/live_worker.py results/gazebo_frames [--hz 10]

Replays the recorded Gazebo camera frames + telemetry through the real onboard
detector (ArucoGeolocator, small-marker decoder on) at camera rate, forever, and
prints one JSON line per frame: processing time, hit/miss, geolocation error and,
for hits, the detector's own evidence crop (base64 JPEG). The laptop's showcase
server reads these lines over SSH. Nothing here is simulated: every number is the
Jetson timing its own detector on real recorded frames.
"""

import argparse
import base64
import json
import math
import os
import sys
import time

import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from perception.geo import ArucoGeolocator, Pose   # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames_dir")
    ap.add_argument("--hz", type=float, default=10.0)
    a = ap.parse_args()
    idx = json.load(open(os.path.join(a.frames_dir, "index.json")))
    mid = idx["marker"]
    tx, ty = idx["truth_enu"]
    frames = []
    for f in idx["frames"]:
        img = cv2.imread(os.path.join(a.frames_dir, f["file"]))
        if img is None:
            continue
        x, y, z = f["pos_enu"]
        roll, pitch, yaw = f["att"]
        frames.append((f, img, Pose(t=f["t"], pos=(y, x, -z), roll=roll, pitch=pitch, yaw=yaw)))
    geo = ArucoGeolocator()
    period = 1.0 / a.hz
    n = 0
    while True:
        for f, img, pose in frames:
            t_start = time.perf_counter()
            dets = geo.process(img, pose)
            ms = (time.perf_counter() - t_start) * 1000.0
            hit = [d for d in dets if d.valid and d.marker_id == mid]
            out = {"seq": n, "file": f["file"], "alt": f["alt"], "ms": round(ms, 2),
                   "found": bool(hit), "id": None, "err": None, "side": None, "how": None}
            if hit:
                d = hit[0]
                n_, e_, _ = d.pos
                out.update(id=d.marker_id, err=round(math.hypot(e_ - tx, n_ - ty), 3),
                           side=round(d.side_px, 1),
                           how="small_decoder" if "small_marker" in " ".join(map(str, d.flags))
                           or (d.flags and d.flags[0] == "small_decoder") else "aruco",
                           crop=base64.b64encode(d.jpeg).decode() if d.jpeg else None)
            print(json.dumps(out), flush=True)
            n += 1
            time.sleep(max(0.0, period - (time.perf_counter() - t_start)))


if __name__ == "__main__":
    main()
