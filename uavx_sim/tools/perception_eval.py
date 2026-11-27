"""Detection and geolocation accuracy of the ArUco pipeline vs altitude, on
synthetic frames from the organisers' camera (640x480, 115 deg, 3 m plate).

    python tools/perception_eval.py                       # CPU baseline
    python tools/perception_eval.py --upscale 2           # 2x upscaled detector input
    python tools/perception_eval.py --alts 20,50,100 --n 300

The frames are rendered with the TRUE pose and geolocated with a NOISY pose
(telemetry error), so the position error includes the attitude and GPS error a
real UAV would have. Synthetic frames are easier than Gazebo or real forest
imagery, so treat the numbers as an upper bound, to be redone on recorded
Gazebo frames. Timings are for THIS PC's CPU, not the Jetson.
"""

import argparse
import math
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from perception import geo, synth      # noqa: E402

ORGANISER = {15: "30/30", 20: "30/30", 25: "26/30", 30: "30/30", 35: "12/30"}   # manual, section 9


def trial(cam, loc, alt, rng, noisy, speed=5.0, occlusion=0.15):
    """One frame with a marker; returns the detection list and the truth."""
    across, along = cam.footprint_m(alt)
    # marker anywhere that keeps the whole 3 m plate inside the image
    ex = across / 2 - 2.0
    ey = along / 2 - 2.0
    if ex <= 0 or ey <= 0:
        return None
    yaw_uav = rng.uniform(-math.pi, math.pi)
    roll, pitch = rng.normal(0, math.radians(1.5), 2)
    true = geo.Pose(t=0.0, pos=(rng.uniform(-50, 50), rng.uniform(-50, 50), -alt),
                    roll=roll, pitch=pitch, yaw=yaw_uav)
    off_across, off_along = rng.uniform(-ex, ex), rng.uniform(-ey, ey)
    # offsets are in the image axes: along = ahead of the UAV, across = to its right
    fwd = np.array([math.cos(yaw_uav), math.sin(yaw_uav), 0.0])
    right = np.array([-math.sin(yaw_uav), math.cos(yaw_uav), 0.0])
    centre = np.array(true.pos) * [1, 1, 0] + off_along * fwd + off_across * right
    mid = int(rng.integers(0, 10))
    myaw = rng.uniform(-math.pi, math.pi)
    blur = speed * 0.008 * cam.fx / alt                      # 8 ms exposure
    img = synth.render(cam, true, mid, centre, myaw, rng,
                       occlude=0.25 if rng.random() < occlusion else 0.0, blur_px=blur,
                       gain=rng.uniform(0.7, 1.3), noise=rng.uniform(2, 5))
    # what the UAV believes (telemetry noise): GPS ~0.3 m, down 0.2 m, attitude ~1 deg, gimbal 0.5 deg
    believed = geo.Pose(t=0.0,
                        pos=(true.pos[0] + rng.normal(0, 0.3), true.pos[1] + rng.normal(0, 0.3),
                             true.pos[2] + rng.normal(0, 0.2)),
                        roll=roll + rng.normal(0, math.radians(0.7)),
                        pitch=pitch + rng.normal(0, math.radians(0.7)),
                        yaw=yaw_uav + rng.normal(0, math.radians(1.0)),
                        g_pitch=-math.pi / 2 + rng.normal(0, math.radians(0.5)))
    t0 = time.perf_counter()
    dets = loc.process(img, believed)
    return dets, mid, centre, (time.perf_counter() - t0) * 1000.0


def stats(e):
    e = np.asarray(e)
    if e.size == 0:
        return "-", "-", "-", "-"
    return (f"{np.median(e):.2f}", f"{np.percentile(e, 95):.2f}", f"{e.max():.2f}",
            f"{math.sqrt(np.mean(e ** 2)):.2f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alts", default="10,15,20,25,30,35,40,50,75,100")
    ap.add_argument("--n", type=int, default=120, help="frames with a marker per altitude")
    ap.add_argument("--empty", type=int, default=40, help="marker-free frames per altitude")
    ap.add_argument("--upscale", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--occlusion", type=float, default=0.15,
                    help="share of frames with a canopy blob over the marker (the organisers never place one under a tree)")
    args = ap.parse_args()
    cam = geo.Camera()
    rng = np.random.default_rng(args.seed)
    print(f"camera {cam.width}x{cam.height}, hfov {math.degrees(cam.hfov):.0f} deg, fx {cam.fx:.1f} px, "
          f"upscale x{args.upscale}; marker {geo.MARKER_SIDE_M} m (plate {geo.PLATE_SIDE_M} m)")
    print(f"{'alt':>4} {'marker px':>9} | {'recall':>7} {'id ok':>6} {'false/empty':>11} | "
          f"{'pos err m: med':>14} {'p95':>5} {'max':>6} {'rmse':>5} | {'ray med':>7} {'p95':>5} | "
          f"{'reproj px':>9} {'jpeg B':>6} {'ms':>5} | organiser")
    for alt in [float(a) for a in args.alts.split(",")]:
        loc = geo.ArucoGeolocator(cam, upscale=args.upscale)
        found = idok = anyvalid = 0
        pnp_err, ray_err, rep, jb, ms = [], [], [], [], []
        n = 0
        for _ in range(args.n):
            r = trial(cam, loc, alt, rng, True, occlusion=args.occlusion)
            if r is None:
                break
            dets, mid, centre, dt = r
            n += 1
            ms.append(dt)
            good = [d for d in dets if d.valid]
            anyvalid += bool(good)
            hit = [d for d in good if d.marker_id == mid]
            idok += bool(hit)
            if hit:
                d = hit[0]
                found += 1
                pnp_err.append(math.hypot(d.pos[0] - centre[0], d.pos[1] - centre[1]))
                ray_err.append(math.hypot(d.pos_ray[0] - centre[0], d.pos_ray[1] - centre[1]))
                rep.append(d.reproj_px)
                jb.append(len(d.jpeg))
        fp = 0
        for _ in range(args.empty):
            across, along = cam.footprint_m(alt)
            true = geo.Pose(t=0.0, pos=(0.0, 0.0, -alt), yaw=rng.uniform(-3, 3))
            img = synth.render(cam, true, None, (0, 0, 0), 0.0, rng, gain=rng.uniform(0.7, 1.3))
            fp += sum(1 for d in loc.process(img, true) if d.valid)
        if n == 0:
            print(f"{alt:>4.0f} {cam.marker_px(alt):>9.1f} | marker does not fit in the image")
            continue
        a = stats(pnp_err)
        b = stats(ray_err)
        wrong = anyvalid - idok
        print(f"{alt:>4.0f} {cam.marker_px(alt):>9.1f} | {found / n:>6.0%} {(idok / max(1, anyvalid)):>6.0%} "
              f"{fp:>4}/{args.empty:<6} | {a[0]:>14} {a[1]:>5} {a[2]:>6} {a[3]:>5} | {b[0]:>7} {b[1]:>5} | "
              f"{np.mean(rep) if rep else float('nan'):>9.2f} {np.mean(jb) if jb else 0:>6.0f} "
              f"{np.mean(ms):>5.1f} | {ORGANISER.get(int(alt), '')}")


if __name__ == "__main__":
    main()
