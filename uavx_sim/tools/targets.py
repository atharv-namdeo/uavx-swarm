"""Target metrics (team table, 27 Nov) from org_categories result files, side by side.

    python tools/targets.py results/org_categories_A.json results/org_categories_B.json ...
"""
import json
import statistics as st
import sys

BEST = {"pass": "110/110", "sites": "1100/1100", "spawn": "~200", "prio": "~140", "combined": "10/10", "silent": "~240-300"}


def summ(path):
    d = json.load(open(path))
    R = d["runs"]
    n = len(R)
    comb = [r for r in R if r["category"] == "combined"]
    spawn = [r["spawn_to_gcs_mean_s"] for r in R if r["spawn_to_gcs_mean_s"] is not None]
    det = [r["detect_to_gcs_mean_s"] for r in R if r.get("detect_to_gcs_mean_s") is not None]
    pn = [v for r in R if r["category"] == "new_priority_task" for v in r["priority_response_s"]]
    pc = [v for r in comb for v in r["priority_response_s"]]
    rs = [v for r in R for v in r.get("hard_fail_resweep_s", []) if v is not None]
    ra = [v for r in R for v in r.get("hard_fail_reassign_s", []) if v is not None]
    nofail = sum(1 for r in R for v in r.get("hard_fail_resweep_s", []) if v is None)
    m = lambda v: round(st.mean(v), 1) if v else None
    return {
        "file": path.split("/")[-1], "runs": n,
        "pass": f"{sum(r['pass']['all'] for r in R)}/{n}",
        "sites": f"{sum(r['reported'] for r in R)}/{sum(r['targets'] for r in R)}",
        "spawn_mean": m(spawn), "detect_to_gcs": m(det),
        "prio_nominal": m(pn), "prio_combined": m(pc),
        "combined": f"{sum(r['pass']['all'] for r in comb)}/{len(comb)}",
        "resweep_mean": m(rs), "resweep_max": max(rs) if rs else None,
        "reassign_mean": m(ra), "reassign_max": max(ra) if ra else None, "never_reswept": nofail,
        "unsafe": sum(r["controller_episodes"] + r["collisions"] for r in R),
        "depleted": sum(r["battery_depletions"] for r in R),
        "min_sep": min(r["min_separation_m"] for r in R),
        "send_to_gcs": m([r["send_to_gcs_mean_s"] for r in R if r.get("send_to_gcs_mean_s") is not None]),
        "within10_send": (f"{sum(r.get('within_10s_of_send') or 0 for r in R)}/{sum(r['reported'] for r in R)}"
                          if any("within_10s_of_send" in r for r in R) else None),
    }


if __name__ == "__main__":
    rows = [summ(p) for p in sys.argv[1:]]
    keys = list(rows[0])
    w = max(len(k) for k in keys)
    for k in keys:
        print(f"{k:<{w}}  " + "  ".join(f"{str(r[k]):>22}" for r in rows))
