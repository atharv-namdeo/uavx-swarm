"""Replay recorded camera frames + telemetry through our detector and time it.

    python3 tools/jetson/replay.py results/gazebo_frames [--reps 20] [--out results/jetson/replay_<host>.json]

Input: a directory with PNG frames and `index.json` as written by `gazebo/cam_test.py`:
    {"marker": id, "truth_enu": [x, y], "frames": [{"alt", "file", "t", "pos_enu", "att"}, ...]}
The truth is the run's site position, used ONLY to score the geolocation error here
(offline benchmark, never in a mission).

For each detector variant (OpenCV ArUco alone; ArUco + the small-marker decoder;
each at 1x and 2x upscale) it reports, per altitude: recall (frames where the
marker was found), geolocation error, and the per-frame processing time
(p50 / p95 / p99 / max over `reps` repetitions of every frame). Same code on the
laptop and on the Jetson, so the two can be compared directly.
"""

import argparse
import json
import math
import os
import platform
import statistics
import sys
import time

import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from perception.geo import ArucoGeolocator, Pose   # noqa: E402

VARIANTS = [("aruco_1x", dict(small=False, upscale=1.0)),
            ("aruco+small_1x", dict(small=True, upscale=1.0)),
            ("aruco_2x", dict(small=False, upscale=2.0)),
            ("aruco+small_2x", dict(small=True, upscale=2.0))]


def cuda_prep():
    """GPU colour conversion + cubic upscale (benchmark B): upload, convert, resize, download.
    ArUco itself stays on the CPU (OpenCV has no CUDA ArUco). Note the Python bindings return
    the GPU result instead of filling a passed-in dst, and download(stream) returns None, so
    this uses return values and synchronous downloads."""
    g_img = cv2.cuda_GpuMat()

    def prep(image, scale):
        g_img.upload(image)
        g_gray = cv2.cuda.cvtColor(g_img, cv2.COLOR_BGR2GRAY)
        gray = g_gray.download()
        if scale == 1.0:
            return gray, gray
        h, w = gray.shape
        work = cv2.cuda.resize(g_gray, (int(w * scale), int(h * scale)),
                               interpolation=cv2.INTER_CUBIC).download()
        return gray, work
    return prep


def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(p / 100.0 * (len(v) - 1))))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames_dir")
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--out", default=None)
    ap.add_argument("--cuda", action="store_true",
                    help="also run every variant with CUDA preprocessing (needs OpenCV built with CUDA)")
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
        frames.append((f["alt"], img, Pose(t=f["t"], pos=(y, x, -z), roll=roll, pitch=pitch, yaw=yaw)))
    host = platform.node()
    out = {"host": host, "machine": platform.machine(), "opencv": cv2.__version__,
           "frames": len(frames), "reps": a.reps, "marker": mid, "variants": {}}
    variants = list(VARIANTS)
    if a.cuda:
        if cv2.cuda.getCudaEnabledDeviceCount() < 1:
            sys.exit("--cuda: this OpenCV build has no CUDA device")
        variants += [(n + "_cuda", dict(kw, prep=True)) for n, kw in VARIANTS]
    print(f"{host} ({platform.machine()}), OpenCV {cv2.__version__}: {len(frames)} frames x {a.reps} reps")
    for name, kw in variants:
        kw = dict(kw)
        use_cuda = kw.pop("prep", False)
        geo = ArucoGeolocator(**kw)
        if use_cuda:
            geo.prep = cuda_prep()
        by_alt = {}
        for alt, img, pose in frames:
            geo.process(img, pose)                       # warm-up (allocations, caches)
            times = []
            for _ in range(a.reps):
                t0 = time.perf_counter()
                dets = geo.process(img, pose)
                times.append((time.perf_counter() - t0) * 1000.0)
            hit = [d for d in dets if d.valid and d.marker_id == mid]
            wrong = [d for d in dets if d.valid and d.marker_id != mid]
            r = by_alt.setdefault(alt, {"n": 0, "hit": 0, "wrong": 0, "err": [], "ms": []})
            r["n"] += 1
            r["hit"] += bool(hit)
            r["wrong"] += len(wrong)
            if hit:
                n_, e_, _ = hit[0].pos
                r["err"].append(math.hypot(e_ - tx, n_ - ty))
            r["ms"] += times
        rows = {}
        all_ms = []
        for alt in sorted(by_alt):
            r = by_alt[alt]
            all_ms += r["ms"]
            rows[str(alt)] = {"recall": f"{r['hit']}/{r['n']}", "wrong_ids": r["wrong"],
                              "err_median_m": round(statistics.median(r["err"]), 3) if r["err"] else None,
                              "ms_p50": round(pct(r["ms"], 50), 2), "ms_p95": round(pct(r["ms"], 95), 2),
                              "ms_p99": round(pct(r["ms"], 99), 2), "ms_max": round(max(r["ms"]), 2)}
        summ = {"ms_p50": round(pct(all_ms, 50), 2), "ms_p95": round(pct(all_ms, 95), 2),
                "ms_p99": round(pct(all_ms, 99), 2), "fps_p50": round(1000.0 / pct(all_ms, 50), 1)}
        out["variants"][name] = {"by_alt": rows, "all": summ}
        print(f"\n{name}: p50 {summ['ms_p50']} ms, p95 {summ['ms_p95']} ms, p99 {summ['ms_p99']} ms "
              f"(~{summ['fps_p50']} fps)")
        for alt, r in rows.items():
            print(f"  {float(alt):4.0f} m  recall {r['recall']:>5}  wrong {r['wrong_ids']}  "
                  f"err {r['err_median_m']}  ms p50/p95/p99 {r['ms_p50']}/{r['ms_p95']}/{r['ms_p99']}")
    path = a.out or os.path.join(ROOT, "results", "jetson", f"replay_{host}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, "w"), indent=1)
    print(f"\n-> {path}")


if __name__ == "__main__":
    main()
