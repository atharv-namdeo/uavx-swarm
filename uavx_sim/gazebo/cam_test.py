"""Camera + ArUco geolocation check in the organisers' uavsim (DEV TOOL, run in the container).

    source /opt/ros/humble/setup.bash && python3 /ace/gazebo/cam_test.py [--alts 15,20,25,30]

DEVELOPMENT ONLY: it reads the run's site schedule (simulator truth) to pick a
marker to fly to and to score the geolocation error. The mission client
(swarm_client.py) never does this (fair-play rule 2). Writes frames + telemetry
for the Jetson replay benchmark to /ace/results/gazebo_frames/.
"""

import argparse
import glob
import json
import math
import os
import sys
import threading
import time

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from mav import Drone                                  # noqa: E402
from perception.geo import ArucoGeolocator, Pose      # noqa: E402


def image_to_bgr(msg):
    a = np.frombuffer(msg.data, np.uint8).reshape(msg.height, msg.step)
    if msg.encoding in ("rgb8", "bgr8"):
        a = a[:, :msg.width * 3].reshape(msg.height, msg.width, 3)
        return cv2.cvtColor(a, cv2.COLOR_RGB2BGR) if msg.encoding == "rgb8" else a.copy()
    if msg.encoding == "mono8":
        return a[:, :msg.width].copy()
    raise ValueError(f"encoding {msg.encoding}")


class Cam(Node):
    def __init__(self, topic):
        super().__init__("ace_cam_test")
        self.frame, self.n = None, 0
        self.create_subscription(Image, topic, self.cb, qos_profile_sensor_data)

    def cb(self, msg):
        self.frame = (msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9, msg)
        self.n += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alts", default="15,20,25,30")
    ap.add_argument("--frames", type=int, default=30)
    ap.add_argument("--passes", default="20,25,28")
    ap.add_argument("--save", type=int, default=3, help="frames saved per altitude for the Jetson replay")
    ap.add_argument("--out", default="/ace/results/gazebo_frames")
    a = ap.parse_args()
    man = json.load(open("/tmp/uavsim/rescue/manifest.json"))
    v = man["vehicles"][0]
    topic = [s["ros"]["topic"] for s in v["capabilities"]["sensors"] if s["kind"] == "camera.rgb"][0]
    run = sorted(glob.glob("/workspace/uavsim/uavsim_runs/ACE_*/ground_truth.json"))[-1]
    gt = json.load(open(run))["rois"]
    start = [r for r in gt if r["appear_s"] == 0.0]
    gx, gy = -606.0, 0.0
    r = min(start, key=lambda r: math.hypot(r["marker"]["enu"][0] - gx, r["marker"]["enu"][1] - gy))
    mid = r["marker"]["aruco_id"]
    other_ids = {q["marker"]["aruco_id"] for q in gt if q is not r}   # other real sites (not false positives)
    px, py = r["marker"]["enu"]
    print(f"[dev] flying to marker {mid} at ENU ({px:.1f}, {py:.1f}) (from {run})")

    rclpy.init()
    cam = Cam(topic)
    threading.Thread(target=rclpy.spin, args=(cam,), daemon=True).start()
    d = Drone(v)
    while d.pos is None:
        time.sleep(0.2)
    d.set_param("WPNAV_SPEED", 1000)
    assert d.arm(), d.statustext[-8:]
    alts = [float(x) for x in a.alts.split(",")]
    d.takeoff(alts[0])
    while d.pos[2] < alts[0] - 1.0:
        time.sleep(0.2)
    d.gimbal_down()
    d.set_speed(10.0)
    geo = ArucoGeolocator()
    out_dir = a.out
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for alt in alts:
        d.goto_enu(px, py, alt)
        while d.dist_to(px, py, alt) > 1.0 or math.hypot(*d.vel[:2]) > 0.3:
            time.sleep(0.2)
        time.sleep(2.0)
        seen, errs, n, last = 0, [], 0, None
        while n < a.frames:
            f = cam.frame
            if f is None or f is last:
                time.sleep(0.02)
                continue
            last = f
            n += 1
            img = image_to_bgr(f[1])
            x, y, z = d.pos
            roll, pitch, yaw = d.att
            pose = Pose(t=f[0], pos=(y, x, -z), roll=roll, pitch=pitch, yaw=yaw)
            dets = [q for q in geo.process(img, pose) if q.valid and q.marker_id == mid]
            if dets:
                seen += 1
                n_, e_, _ = dets[0].pos
                errs.append(math.hypot(e_ - px, n_ - py))
            if n <= a.save:
                cv2.imwrite(f"{out_dir}/m{mid}_alt{int(alt)}_{n}.png", img)
                rows.append({"alt": alt, "frame": n, "t": f[0], "pos_enu": d.pos, "att": d.att,
                             "file": f"m{mid}_alt{int(alt)}_{n}.png"})
        e = sorted(errs)
        print(f"alt {alt:4.0f} m: detected {seen}/{n} frames, geolocation error "
              + (f"median {e[len(e) // 2]:.2f} m, max {e[-1]:.2f} m" if e else "-")
              + f"   (camera frames so far {cam.n})")
    # cruise-speed flyovers: how many frames see the marker in one pass at 10 m/s
    for alt in [float(x) for x in a.passes.split(",") if x]:
        x0, x1 = px - 90.0, px + 90.0
        d.goto_enu(x0, py, alt)
        while d.dist_to(x0, py, alt) > 1.5:
            time.sleep(0.2)
        time.sleep(1.0)
        d.goto_enu(x1, py, alt)
        hits, wrong, frames, last, errs, t0 = 0, 0, 0, None, [], d.t_boot
        while d.dist_to(x1, py) > 2.0:
            f = cam.frame
            if f is None or f is last:
                time.sleep(0.01)
                continue
            last = f
            frames += 1
            x, y, z = d.pos
            roll, pitch, yaw = d.att
            pose = Pose(t=f[0], pos=(y, x, -z), roll=roll, pitch=pitch, yaw=yaw)
            for q in geo.process(image_to_bgr(f[1]), pose):
                if not q.valid:
                    continue
                n_, e_, _ = q.pos
                if q.marker_id == mid and math.hypot(e_ - px, n_ - py) < 8.0:
                    hits += 1
                    errs.append(math.hypot(e_ - px, n_ - py))
                elif q.marker_id == mid or q.marker_id not in other_ids:
                    wrong += 1
        speed = 180.0 / max(1e-3, d.t_boot - t0)
        e = sorted(errs)
        print(f"pass at {alt:4.0f} m, {speed:.1f} m/s: marker in {hits} of {frames} frames, "
              f"wrong {wrong}, error median {e[len(e) // 2] if e else float('nan'):.2f} m")
    json.dump({"marker": mid, "truth_enu": [px, py], "frames": rows},
              open(f"{out_dir}/index.json", "w"), indent=1)
    sx, sy, _ = d.spawn
    d.goto_enu(sx, sy, alts[0])
    while d.dist_to(sx, sy) > 1.0:
        time.sleep(0.2)
    d.land_here()
    while d.armed:
        time.sleep(0.5)
    print("landed")
    rclpy.shutdown()


if __name__ == "__main__":
    main()
