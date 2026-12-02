"""Numbers for the Stage 2 technical report (section 10 table, section 7 disturbance table, appendix): mean and
population std over runs, per organiser category and pooled, from the final-code result files.

    cd uavx_sim && python3 tools/report_metrics.py docs/report/metrics_r100.json [tag ...]

Default tags: r100_Y_n100 r100_Y_hn100 r100_Y_finn (R_COMM 100, seeds 0-79, 800 runs, round 40)."""
import json, statistics as st, collections, os, sys
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
TAGS = sys.argv[2:] or ["r100_Y_n100", "r100_Y_hn100", "r100_Y_finn"]
rs = [r for t in TAGS for r in json.load(open(f"{R}/org_categories_{t}.json"))["runs"]]
print(len(rs), "runs from", ", ".join(TAGS))
def ms(v):
    v = [x for x in v if x is not None]
    return (round(st.mean(v), 2), round(st.pstdev(v), 2), len(v)) if v else None
by = collections.defaultdict(list)
for r in rs: by[r["category"]].append(r)
out = {}
def agg(lst):
    rep = sum(r["reported"] for r in lst); tot = sum(r["targets"] for r in lst)
    w10 = sum(r["within_10s_of_send"] or 0 for r in lst)
    return dict(n=len(lst), pass_=sum(r["pass"]["all"] for r in lst), sites=f"{rep}/{tot}", completion=round(100 * rep / tot, 2),
                completion_runs=ms([100 * r["reported"] / r["targets"] for r in lst]),
                spawn=ms([r["spawn_to_gcs_mean_s"] for r in lst]), detect=ms([r["detect_to_gcs_mean_s"] for r in lst]),
                send=ms([r["send_to_gcs_mean_s"] for r in lst]), w10=round(100 * w10 / max(1, rep), 2),
                conn=ms([r["connectivity_pct"] for r in lst]), hb=ms([r["hb_pdr_pct"] for r in lst]),
                cov=ms([r["coverage_pct"] for r in lst]), end=ms([r["sim_time_s"] for r in lst]),
                minsep=round(min(r["min_separation_m"] for r in lst), 2), minsep_mean=ms([r["min_separation_m"] for r in lst]),
                coll=sum(r["collisions"] for r in lst), ctrl=sum(r["controller_episodes"] for r in lst),
                fence=sum(r["geofence_violations"] for r in lst), dep=sum(r["battery_depletions"] for r in lst),
                gossip=ms([r["gossip_handovers"] for r in lst]), carrier=ms([r["delivered_by_carrier"] for r in lst]),
                shadows=ms([len(r["shadows"]) if isinstance(r["shadows"], list) else r["shadows"] for r in lst]),
                resweep=ms([v for r in lst for v in (r["hard_fail_resweep_s"] or [])]),
                reassign=ms([v for r in lst for v in (r["hard_fail_reassign_s"] or [])]),
                heard=ms([r["heard_after_blackout"] for r in lst if isinstance(r["heard_after_blackout"], (int, float))]),
                apron=ms([r["apron_grants"] for r in lst]), revokes=sum(r.get("apron_revokes", 0) for r in lst),
                minbatt=round(min(r["min_airborne_battery_pct"] for r in lst), 1))
for c, lst in by.items(): out[c] = agg(lst)
out["ALL_DIST"] = agg([r for r in rs if r["category"] != "baseline"])
out["ALL"] = agg(rs)
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "metrics.json", "w"), indent=1)
for k, v in out.items():
    print(k, {x: v[x] for x in ("n", "pass_", "sites", "spawn", "send", "w10", "conn", "hb", "minsep", "resweep", "reassign", "heard", "gossip", "carrier", "end")})
