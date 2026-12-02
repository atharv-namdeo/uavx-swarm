"""Score a Gazebo run AFTER it ends: our client's results.json against the organisers' ground truth from their run
log. Evaluation only: the mission client never reads ground truth (tests/test_fair_play.py).

    python3 tools/score_gazebo_run.py results/gazebo_runs/<UTC>/results.json <ground_truth.json | ACE_<UTC>.tar.gz>
        [--id G1] [--disturbances "..."] [--offset S]

Prints a JSON object with the per-site table and a "row" ready for docs/report/gazebo_results.json["runs"].
Times: our t = 0 is the newest autopilot boot time when the client started (results.json t_zero_autopilot_s); the
organisers' appear_s is taken as Gazebo time, so a site appears at our t = appear_s - offset (default: t_zero)."""
import argparse
import json
import math
import tarfile


def ground_truth(path):
    if path.endswith((".tar.gz", ".tgz", ".tar")):
        with tarfile.open(path) as tf:
            m = [x for x in tf.getmembers() if x.name.endswith("ground_truth.json")]
            if not m:
                raise SystemExit(f"no ground_truth.json in {path}")
            return json.load(tf.extractfile(m[0]))
    return json.load(open(path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("truth")
    ap.add_argument("--id", default="G1")
    ap.add_argument("--disturbances", default="")
    ap.add_argument("--offset", type=float, default=None)
    a = ap.parse_args()
    r = json.load(open(a.results))
    gt = ground_truth(a.truth)
    rois = gt["rois"] if isinstance(gt, dict) and "rois" in gt else gt
    off = a.offset if a.offset is not None else float(r.get("t_zero_autopilot_s", 0.0))
    det = r.get("gcs_detections") or {}
    t_end = float(r.get("sim_time_s", 0.0))
    sites, delays, errs = [], [], []
    for q in rois:
        mid = q["marker"]["aruco_id"]
        x, y = q["marker"]["enu"][:2]
        appear = float(q.get("appear_s", 0.0)) - off
        d = det.get(f"M{mid}")
        row = {"marker": mid, "appear_s": round(appear, 1), "reported_s": None, "appear_to_gcs_s": None, "error_m": None}
        if appear > t_end:
            row["note"] = "appears after the run ended"
        if d:
            row["reported_s"] = round(float(d["t_rx"]), 1)
            row["appear_to_gcs_s"] = round(float(d["t_rx"]) - max(0.0, appear), 1)
            row["error_m"] = round(math.hypot(float(d["x"]) - x, float(d["y"]) - y), 2)
            delays.append(row["appear_to_gcs_s"])
            errs.append(row["error_m"])
        sites.append(row)
    due = [s for s in sites if "note" not in s]
    sf = r.get("safety", {})
    landed = len(sf.get("landings", []))
    failed = sum(1 for f in r.get("faults", []) if f.get("type") == "uav_failure")
    n = int(r.get("n_drones", 0)) or None
    out = {
        "run": a.results, "end_reason": r.get("end_reason"), "sim_time_s": t_end, "wall_s": r.get("wall_s"),
        "rtf": r.get("rtf"), "offset_s": off,
        "sites_reported": sum(1 for s in due if s["reported_s"] is not None), "sites_due": len(due),
        "appear_to_gcs_mean_s": round(sum(delays) / len(delays), 1) if delays else None,
        "position_error_mean_m": round(sum(errs) / len(errs), 2) if errs else None,
        "min_separation_m": sf.get("min_separation_m"), "controller_caused_episodes": sf.get("controller_caused_episodes"),
        "collisions": sf.get("collision_proxy_episodes"), "geofence_violations": sf.get("geofence_violations"),
        "battery_depletions": sf.get("battery_depletions"), "landed": landed, "failed_uavs": failed, "n_drones": n,
        "connectivity_pct": (r.get("communication") or {}).get("connectivity_pct"),
        "sites": sites,
    }
    out["row"] = {
        "id": a.id, "duration_s": f"{t_end:.0f}", "disturbances": a.disturbances or "none",
        "sites": f"{out['sites_reported']}/{out['sites_due']}",
        "spawn_to_gcs_s": f"{out['appear_to_gcs_mean_s']}" if delays else "-",
        "min_sep_m": f"{sf.get('min_separation_m')}",
        "landed_fence_battery": f"{landed}/{(n or 0) - failed} · {sf.get('geofence_violations')} · {sf.get('battery_depletions')}",
    }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
