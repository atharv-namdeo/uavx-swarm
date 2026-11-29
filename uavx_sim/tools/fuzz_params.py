"""Robustness sweep: random params.yaml values x random organiser categories x new seeds.

Each case runs in a fresh Python process (params.yaml is read at import), so one crash or
hang never takes the sweep down. Writes one JSON line per case to results/fuzz.jsonl and
prints anything that crashed, timed out, broke R_SAFE (controller-caused), hit the
geofence or emptied a battery.

    python tools/fuzz_params.py --cases 300 --jobs 4 --seed 1
"""
import argparse, json, os, random, subprocess, sys, tempfile, concurrent.futures as cf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = ["baseline", "uav_failure", "double_failure", "failsafe_failure", "uav_radio_outage",
        "swarm_blackout", "gcs_blackout", "packet_loss", "battery_fault", "combined"]

ONE = r'''
import json, os, sys, traceback
os.environ["UAVX_PROFILE"] = "stage2"; os.environ.setdefault("UAVX_WORLD", "organiser")
sys.path.insert(0, os.path.join(sys.argv[1], "tools")); sys.path.insert(0, os.path.join(sys.argv[1], "controllers", "swarm_supervisor"))
import org_categories as O
cat, seed = sys.argv[2], int(sys.argv[3])
sc = [c for c in O.CATEGORIES if c[0] == cat][0][2]
try:
    r = O.run((cat, sc, seed))
    keep = ("reported", "targets", "missed", "spawn_to_gcs_mean_s", "min_separation_m", "controller_episodes",
            "collisions", "geofence_violations", "battery_depletions", "pass")
    print("RESULT " + json.dumps({k: r[k] for k in keep}))
except Exception:
    print("CRASH " + json.dumps(traceback.format_exc().splitlines()[-6:]))
'''


def case(args):
    i, rcomm, rsafe, tmax, cat, seed, timeout = args
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
        f.write(f"R_SAFE: {rsafe}\nR_COMM: {rcomm}\nT_MAX_BATTERY: {tmax}\n")
        path = f.name
    env = dict(os.environ, UAVX_PARAMS=path)
    env.pop("UAVX_RCOMM", None); env.pop("UAVX_RSAFE", None)
    rec = {"i": i, "R_COMM": rcomm, "R_SAFE": rsafe, "T_MAX": tmax, "cat": cat, "seed": seed}
    try:
        p = subprocess.run([sys.executable, "-c", ONE, ROOT, cat, str(seed)], env=env,
                           capture_output=True, text=True, timeout=timeout)
        out = [l for l in p.stdout.splitlines() if l.startswith(("RESULT ", "CRASH "))]
        if not out:
            rec["status"] = "error"; rec["detail"] = (p.stderr or "")[-600:]
        elif out[-1].startswith("CRASH "):
            rec["status"] = "crash"; rec["detail"] = json.loads(out[-1][6:])
        else:
            rec["status"] = "ok"; rec.update(json.loads(out[-1][7:]))
    except subprocess.TimeoutExpired:
        rec["status"] = "timeout"
    finally:
        os.unlink(path)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", type=int, default=100)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--seed0", type=int, default=1000, help="first world seed (kept apart from the benchmark seeds)")
    ap.add_argument("--timeout", type=float, default=900.0)
    ap.add_argument("--rcomm", default="20,120", help="R_COMM range (m)")
    ap.add_argument("--rsafe", default="10,40", help="R_SAFE range (m)")
    ap.add_argument("--tmax", default="10,40", help="T_MAX_BATTERY range (min)")
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "fuzz.jsonl"))
    a = ap.parse_args()
    rng = random.Random(a.seed)
    jobs = []
    for i in range(a.cases):
        rc, rs, tm = ([float(v) for v in x.split(",")] for x in (a.rcomm, a.rsafe, a.tmax))
        jobs.append((i, round(rng.uniform(*rc)), round(rng.uniform(*rs)), round(rng.uniform(*tm)),
                     rng.choice(CATS), a.seed0 + i, a.timeout))
    bad = 0
    with open(a.out, "a") as fo, cf.ThreadPoolExecutor(a.jobs) as ex:
        for rec in ex.map(case, jobs):
            fo.write(json.dumps(rec) + "\n"); fo.flush()
            flag = rec["status"] != "ok" or rec.get("controller_episodes", 0) or rec.get("collisions", 0) \
                or rec.get("geofence_violations", 0) or rec.get("battery_depletions", 0)
            if flag:
                bad += 1
                print("FLAG", json.dumps(rec), flush=True)
    print(f"FUZZ_DONE cases={a.cases} flagged={bad}", flush=True)


if __name__ == "__main__":
    main()
