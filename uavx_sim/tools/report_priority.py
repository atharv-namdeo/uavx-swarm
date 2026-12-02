"""Emergency-task (new high-priority region) test with the final code: UAVX_PRIORITY=1, regions announced at
500 s and 1200 s, R_COMM from params.yaml, seeds 0-19.   cd uavx_sim && python3 tools/report_priority.py docs/report/priority_r100.json"""
import os, sys, json
os.environ["UAVX_PROFILE"] = "stage2"; os.environ["UAVX_WORLD"] = "organiser"; os.environ["UAVX_PRIORITY"] = "1"
sys.path.insert(0, "tools"); sys.path.insert(0, "controllers/swarm_supervisor")
import org_categories as O
from multiprocessing import Pool
SC = [(500.0, "new_poi", None), (1200.0, "new_poi", None)]
if __name__ == "__main__":
    with Pool(4) as p:
        rs = p.map(O.run, [("new_priority_task", SC, s) for s in range(20)])
    json.dump(rs, open(sys.argv[1], "w"))
    resp = [v for r in rs for v in r["priority_response_s"]]
    print("runs", len(rs), "pass", sum(r["pass"]["all"] for r in rs), "regions", sum(r["priority_regions"] for r in rs),
          "responded", len([v for v in resp if v is not None]), "mean resp", round(sum(v for v in resp if v) / max(1, len([v for v in resp if v])), 1),
          "max", max(v for v in resp if v), "sites", sum(r["reported"] for r in rs), "minsep", min(r["min_separation_m"] for r in rs),
          "spawn", round(sum(r["spawn_to_gcs_mean_s"] for r in rs) / len(rs)))
