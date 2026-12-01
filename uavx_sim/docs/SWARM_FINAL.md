# Final swarm configuration, 28–30 Nov 2026: merged version vs final-submission version

Python simulator, organisers' world (`UAVX_PROFILE=stage2 UAVX_WORLD=organiser`): 1 km × 1 km forest, 8 UAVs
(7 searchers + 1 standby), params.yaml R_COMM 50 m, R_SAFE 20 m, T_MAX_BATTERY 20 min.
Benchmark: `tools/org_categories.py`, the 10 organiser categories (no priority tasks, organisers 28 Nov).

- **Final submission** = branch `team-final` (the team's final-submission code: organisers' 28 Nov answers,
  120 s battery swap, Jetson-measured detector, 10 s rule from send, shadow search on).
- **Merged** = branches `merged` / `main`: the same rules plus our swarm fixes (list below), cruise 12 m/s. Current defaults.

Both versions run the same seeds, so every row is the same 400 situations (40 worlds × 10 categories).
Seeds 0–19 were used while tuning; seeds 20–39 were never used for tuning.

The head-to-head and stress sections further down were run under the 28 Nov rules (R_COMM 50, the old fence
rectangle). The organisers changed both on 30 Nov; the next section is the re-validation under the new rules.

## 30 Nov organisers' update: R_COMM 100, new geofence

What the organisers changed (email, 30 Nov; uavsim and docker repos updated):

- `test/params.yaml`: **R_COMM 100 m** (was 50). R_COMM is a parameter they will vary in the judged runs.
- The forest is 1000 m × 1000 m centred on the origin. The GCS is at (−615, 0) on a 30 m × 42 m apron
  (x −630..−600, y −21..21). A 100 m open corridor (x −600..−500, y −500..500) separates the apron from the forest.
- **Geofence = forest + corridor + GCS site.** West of x = −600 only the apron is inside.

What that broke, and what we changed:

| Problem under the new rules | Change | Switch (default) |
|---|---|---|
| Our fence was one rectangle (x −640..500, y ±500): it allowed the ground west of the corridor beside the apron, now outside. Our mule contact slots (−625, ±32) and the final-submission version's (−615, ±42) are both **outside the new fence** (\|y\| > 21 west of x −600): a mule would hover outside the geofence for the whole mission. | The fence is the union of the corridor + forest and the apron (`config.FENCE_RECTS`). Every waypoint is clamped to the nearest point inside the union, and the geofence check counts any UAV position outside it. | `UAVX_FENCE2=1` |
| Fixed slot positions cannot suit every R_COMM the judges may pick. | The two mule slots are computed at start-up from R_COMM, R_SAFE, the pads in use and the fence (`config._fence_slots`): as far toward the forest as 0.7 R_COMM of the GCS antenna allows (3-D), R_SAFE + 2 m from every pad in use, mirrored in y, 3 m inside the fence. R_COMM 100: (−547, ±11) at 12 m, 59 m from the nearest pad. R_COMM 50: (−584, ±11) at 12 m. R_COMM 40: (−582, ±11) at 10 m. R_COMM 150: (−520, ±11). | `UAVX_MULEFIX=1` |
| R_COMM 30: no slot is both in reach and clear of the pads, so the slots fall back to the apron itself, (−627, ±11) at 15 m. In gcs_blackout seed 44 a UAV was pinned in the apron's fence corner for 190 s, 18 m from the UAV cleared to land, which had right of way and never yielded (17.3 m, a controller-caused episode). | When the slots are on the apron (R_COMM below 32 m), the UAV cleared for the apron keeps right of way only when it is right over its own pad (within 3 m, at any height, so it can start its descent); elsewhere it yields like everyone else. A first version gave right of way only once it was below its layer: it could then never start the descent while others held ~60 m away on lower layers (R_COMM 30 baseline seed 50: 225 s over its pad, then 3 battery landings). R_COMM 30, seeds 40–59: 189 → 195/200, closest approach 17.3 → 25.2 m, no stranded UAV. Off for every R_COMM ≥ 32 m, so no other result changes. | `UAVX_APRONFINAL=1` (auto) |
| The apron is now a dead end (30 m × 42 m, fenced on three sides). The first re-validation (round 36) found a deadlock: a UAV that had just taken off released the apron 35 m from its pad, the GCS cleared a UAV flying head-on at it to land, and the lander (which never yields) pushed it back into the apron's fence corner (−630, −21). The lander then would not close in on it (hard floor), so neither moved; the rest of the fleet queued in the corridor until their batteries ran out and they landed in place (baseline seed 77 at R_COMM 100: 7 battery landings, 3 sites missed). Same pattern in 4 more runs (R_SAFE 30 failsafe 46/49, R_COMM 50 swarm_blackout 22, uav_radio_outage 77), some of which still counted as a pass. | Deadlock breaker: a lander at its layer that gets no closer to its pad for 15 s while another UAV is within R_SAFE + 3 m of it loses the clearance for 30 s (it goes to its holding point), so the pinned UAV can get out. All 5 runs: no stall, no battery landing. It acts only in a stall, so every run without one is unchanged. Results now also count battery landings in place (`battery_landings`) and withdrawn clearances (`apron_revokes`). | `UAVX_APRONFIX=1` |
| `params.yaml` and the battery stress files had R_COMM 50. | `params.yaml` = the organisers' new `test/params.yaml`; `tools/params/batt*.yaml` R_COMM 100. | — |

Results under the new rules (current defaults, 12 m/s; "unsafe" = controller-caused episodes below R_SAFE plus
collisions; fence = geofence violations under the new fence):

<!-- nov30-table -->
| Condition (current defaults) | Pass | Sites | Site→GCS | Unsafe | Closest | Fence / depleted | Stranded* |
|---|---|---|---|---|---|---|---|
| R_COMM 100 (organisers' default), seeds 0–39 | 396/400 | 3995/4000 | 199 s | 0 | 22.0 m | 0 / 0 | 0 |
| R_COMM 100, fresh seeds 40–79 (never tuned on) | 392/400 | 3992/4000 | 209 s | 0 | 22.4 m | 0 / 0 | 0 |
| R_COMM 50, seeds 0–39 | 391/400 | 3989/4000 | 204 s | 0 | 22.0 m | 0 / 0 | 0 |
| R_COMM 30, seeds 40–59 (slots on the apron) | 195/200 | 1995/2000 | 227 s | 0 | 25.2 m | 0 / 0 | 0 |
| R_COMM 35, seeds 40–49 | 100/100 | 1000/1000 | 218 s | 0 | 22.6 m | 0 / 0 | 0 |
| R_COMM 40, seeds 40–49 | 99/100 | 999/1000 | 216 s | 0 | 22.1 m | 0 / 0 | 0 |
| R_COMM 50, seeds 40–49 | 99/100 | 999/1000 | 212 s | 0 | 22.8 m | 0 / 0 | 0 |
| R_COMM 150, seeds 40–49 | 99/100 | 999/1000 | 195 s | 0 | 23.2 m | 0 / 0 | 0 |
| R_SAFE 30 m, seeds 40–49 | 100/100 | 1000/1000 | 200 s | 0 | 32.5 m | 0 / 0 | 0 |
| T_MAX_BATTERY 15 min, seeds 40–49 | 99/100 | 999/1000 | 210 s | 0 | 22.8 m | 0 / 0 | 0 |
| T_MAX_BATTERY 30 min, seeds 40–49 | 100/100 | 1000/1000 | 207 s | 0 | 24.0 m | 0 / 0 | 0 |
<!-- /nov30-table -->

<!-- nov30-notes -->
Unsafe = controller-caused episodes below R_SAFE plus collisions. Fence = geofence violations under the new fence. *Stranded = UAVs that landed in place because they could not reach home, outside the two categories with a scripted −40 % battery fault (battery_fault, combined), where the hit UAV does this by design.

Final-submission version (branch `team-final`) under the new rules, R_COMM 100, seeds 0–9 (100 runs, new-fence check added to its metrics only; `results/org_categories_r100_F_newfence.json`): 100/100 runs with a geofence violation (its mule slots (−615, ±42) are outside the fence), 0/100 passing every check, closest approach 20.2 m.
<!-- /nov30-notes -->

Same pass counts as before the apron fix wherever no stall happened (every set within ±0, R_COMM 100 fresh seeds 390 → 392:
the two deadlock runs, baseline and uav_radio_outage seed 77, now pass). Result files: `results/org_categories_{r100_,}Y_*.json`
and `r30_Z_rc30{,b}` (final code, rounds 40–41), `{r100_,r30_,r40_,r150_,}N_*`, `r100_{n100,hn100,finn}`, `{n50,hn50}` (round 36,
before the apron fix), `r100_X_*` (round 39, `UAVX_APRONFIX=2`). Round scripts: `results/rounds/round36.sh`–`round41.sh`.

## Head to head, seeds 0–39 (400 runs each)

| Metric | Final submission | **Merged** |
|---|---|---|
| Runs passing every check | 369/400 (92.3%) | **392/400 (98.0%)** |
| &nbsp;&nbsp;seeds 0–19 (tuning) | 187/200 | **197/200** |
| &nbsp;&nbsp;seeds 20–39 (never tuned on) | 182/200 | **195/200** |
| Sites found and reported | 3959/4000 | **3990/4000** |
| Site appears → report at GCS (mean) | 303 s | **207 s** |
| Reports within 10 s of sending | 98.7% | **99.2%** |
| Closest approach between any two UAVs | 10.9 m | **22.8 m** (R_SAFE 20 m) |
| Safety violations / batteries depleted | 0 / 0 | 0 / 0 |
| Combined category | 29/40 | **33/40** |

Per category (runs passing, of 40):

| Category | Final submission | **Merged** |
|---|---|---|
| baseline | 39 | **40** |
| uav_failure | 36 | **39** |
| double_failure | 33 | **40** |
| failsafe_failure | 35 | **40** |
| uav_radio_outage | 39 | **40** |
| swarm_blackout | 40 | 40 |
| gcs_blackout | 40 | 40 |
| packet_loss | 39 | **40** |
| battery_fault | 39 | **40** |
| combined | 29 | **33** |

Ahead in 8 categories, level in 2, behind in none.

Result files: `results/org_categories_{f0_team_final,hf_team_final}.json` (final submission),
`results/org_categories_{v0,hv0}.json` (merged, current defaults, 12 m/s: 392/400). Earlier steps on the same seeds:
`{d0,hd0}` 391/400 at 10 m/s with every other fix; `{s1_spanpush,hs1}` 388/400 before the failsafe-descent separation
and the if-lost briefing.

## What the merged version fixes, and why

| Issue in the final-submission version | Fix in merged | Switch (default) |
|---|---|---|
| Mule contact slots, (-615, ±42) at cruise height, were 49–52 m from the GCS antenna: at the edge of a 50 m radio. A mule could hover for minutes without its imagery getting through. | Slots (-625, ±32), mule descends to 15 m: ~36 m from the antenna. | `UAVX_MULEFIX=1` |
| Far-strip searchers flew ~1 km home after 300 s of silence, though silence is normal for them, leaving the strip unswept. Main cause of late and missed sites. | Lost-link return after 900 s; the battery return and the GCS battery bound already cover a real loss. | `UAVX_ABORT=900` |
| An early-swap rule sent the whole fleet home at once at ~1550 s. | Off. | `UAVX_EARLYSWAP=0` |
| A strip sat empty while its searcher swapped batteries. | The standby launches ahead of the predicted return and takes the strip over in the air (relay-race handover). | `UAVX_RELIEF=1` |
| A relief/shadow UAV sweeping the same way as the owner could chase it for ~10 min. | It sweeps against the owner's direction, so they meet within half a lap. | `UAVX_CIRC=1` |
| Search at 22 m: 3 passes per strip. | 25 m: 2 passes per strip, detection unchanged up to 30 m. | `UAVX_BASEALT=25` |
| When a lost UAV's strips were merged into a neighbour's, the neighbour (out of range) often never got the new span and swept only its old strip, sometimes for 10+ min. | The new span goes into the neighbour's task at once, so the first command it hears carries it. 192 → 195/200 (seeds 0–19), 191 → 193/200 (seeds 20–39), report time unchanged. | `UAVX_SPANPUSH=1` |
| With a shorter radio in params.yaml (R_COMM 30 m) the mule slots were out of range: reports only arrived on landing (seed 41 baseline: 7/10). | Below ~45 m the slots move to (-633, ±11) at 12 m (~23 m from the antenna, 21 m+ from every pad). Seed 41: 10/10. R_COMM 50 unchanged. | `UAVX_MULEADAPT=1` |
| Other UAVs kept clear of a failsafe descent only from below: one cruising above a falling UAV could pass its column at 16–18 m (seen in two variant runs; 20.2 m in the defaults). | A UAV within R_SAFE vertically of a failsafe descent, above or below, keeps R_SAFE + margin horizontally and side-steps round it. Same 400 outcomes; closest approach 20.2 → 22.9 m. | `UAVX_EMSEP=1` |
| With no standby left, a silent searcher's strips went to a neighbour only when the GCS presumed it lost (its battery bound), and the neighbour was usually out of range by then: it swept its old strip for up to ~15 min more (double_failure seed 11: the neighbour launched 46 s before the presumption and missed two sites). | Every command to a searcher lists the silent neighbours that are already overdue (past the latest time a live UAV would have landed) whose strips it would get, and when. If it hears nothing newer by then, it takes them on its own. Seeds 0–19: 195 = 195/200; seeds 20–39: 193 → 196/200; combined 30 → 34/40; categories without failures unchanged run by run. | `UAVX_IFLOST=2` |
| With 15 min batteries, a 180 s GCS radio blackout ran five live searchers past their battery bound: the GCS presumed them all lost within a minute, and merging one lost UAV at a time made two spans overlap, after which the merge raised an exception and stopped the GCS (stress test, T_MAX 15 min). The final-submission code has the same merge loop (`gcs.py`, `v = min(cand, key=width)`); its 15 min run did not happen to hit it. | The GCS does not count time its own radio was down toward presuming a UAV lost, and the strips of UAVs lost in the same step are merged as one run, so spans can never overlap. Default runs unchanged (checked against the 400-run results). | `UAVX_DEAF=1`, always on |
| In a crowd at the GCS (R_COMM 40, combined seed 44) one UAV was pinned at the geofence and another was pushed onto it by the sum of its other neighbours' avoidance pushes: 18.9 m, a controller-caused episode. | Safety net: once two UAVs are closer than R_SAFE + 1.5 m (3-D), the summed avoidance push of each may no longer move it toward the other. That run: 21.4 m, no episode. It cannot change any run that stays above R_SAFE + 1.5 m: none of the 1,700 final-default and stress runs except that one came that close. | `UAVX_AVOIDGUARD=2` |
| With a short radio (R_COMM 22) and a smaller R_SAFE (16 m) a mule arriving at cruise height over another mule hovering at the same delivery slot was 17.8 m above it, so no hold engaged, and it descended onto it (15.7 m; robustness sweep). The 12 m vertical yield assumed R_SAFE ≥ ~18 m. | Vertical safety net: inside R_SAFE horizontally, a UAV does not climb or descend toward another once they are within R_SAFE + 1.5 m (3-D), and backs off inside R_SAFE + 0.5. That run: 16.0 m. Cannot act in a run that stays above R_SAFE + 1.5 m (no validated run does). | `UAVX_VSEP=1` |
| The Gazebo client (`gazebo/swarm_client.py`) put `controllers/swarm_supervisor/` first on the import path, where `perception.py` (the Webots person counter) hides the `perception/` ArUco package: `from perception.geo import ...` failed at start-up, so a real Gazebo run would have stopped before take-off (found 29 Nov by the new fake-autopilot test). | Import order fixed; `gazebo/fake_sitl_run.py` runs the full client against 8 kinematic fake ArduCopters (launch, search, hard failure, GCS blackout, landing) in about a minute, no Gazebo needed. | always |
| Cruise speed 10 m/s (our stage-2 assumption, not an organiser rule): ~180 s of the ~250 s report time was waiting for a drone to fly over the site, ~70 s carrying the report home. | 12 m/s, an ordinary ArduCopter cruise (the Gazebo client sets `WPNAV_SPEED` 1200). Seeds 0–39: 391 → 392/400, report 250 → 207 s; fresh seeds 40–79: 390 → 395/400, 261 → 217 s; every stress condition equal or better (table below). The battery model is per minute of flight, so faster flight costs no charge here; on a real airframe 12 m/s is near the best-endurance speed. 14 m/s was also tested (397/400, 179 s; see 'Cruise speed') but is not the default. | `UAVX_SPEED=12` |
| At 12 m/s, R_COMM 40, combined seed 44: a UAV landing on its pad aborted (its pad was inside the keep-out of a failsafe descent 11 m away), climbed back to its cruise layer to divert, and crossed the falling UAV at 10.9 m; as the UAV cleared for the apron it also ignored every yield. | Near a failsafe descent above it, a UAV that is nearly down on its pad finishes landing, any other low UAV holds instead of climbing toward it, and the apron owner yields like everyone else. That run: 22.9 m. Failure categories, seeds 0–39 at 10 m/s: 198/200 runs identical, 2 changed, both still pass with more separation. | `UAVX_KEEPLAND=1` |
| A standby lost while shadowing dropped out of the GCS log silently. | Logged as presumed lost ("one standby fewer"). Log only, no behaviour change. | always on |

## Tried and rejected (measured, then switched off)

| Idea | Result | Switch |
|---|---|---|
| Batched delivery: a far searcher keeps searching and carries several reports home in one trip | Report time 248 → 427 s, combined 16 → 11/20, closest approach 14.8 m. | `UAVX_MULEDEFER` (off) |
| Shadow search off | 386/400 vs 388/400 with it; on runs where a hard failure hit a working searcher, 144/158 (91%) vs 124/130 (95%) with shadow. Kept on. | `UAVX_SHADOW=0` |
| Round 14 (on the merged version): no standby, rolling relief rotation, faster shadow proof (120 s), earlier shadow (180 s) | None beat the merged defaults on seeds 0–19. | `UAVX_SPARES=0`, `UAVX_ROTATE=1`, `UAVX_SHADOWPROOF=120`, `UAVX_SHADOW=180` |
| Mule linger after its imagery is acked (27 Nov) | Lost 3–4 passes on held-out seeds. | `UAVX_LINGER` (off) |
| Pass resume: after a mule trip, go back to the point of the pass where it left (29 Nov) | Seeds 0–19: 195 = 195/200. Seeds 20–39: 190 vs 193/200 (new misses on seeds 23, 25, 33, 39). Re-tested on the final defaults (seeds 0–39 and new seeds 80–99, 600 runs): 588 vs 585 passing, 5986 vs 5981 sites, but 5885 vs 5930 reports within 10 s of sending (−45; e.g. baseline seed 84: two 1-hop reports at 12 s and 18 s). The organisers' 10 s rule counts per report, so off. | `UAVX_RESUME` (off) |
| A shadow's "met it, alive" counts as a sign of life when choosing whom to shadow next (29 Nov) | 195 = 195 and 193 = 193/200: fixes 3 combined runs, loses 3 single-failure runs on seed 33. Report time −4 s. No net gain. | `UAVX_METALIVE` (off) |
| Both of the above | 194/200 and 188/200. | — |
| Partial pass credit: a pass left part-way counts as part-swept when picking the next pass (29 Nov) | Seeds 0–19: 193 vs 195/200, report time +5 s. | `UAVX_CREDIT` (off) |
| Wide avoid guard (mode 1): the summed avoidance push never closes in on a UAV inside R_SAFE + 12 m horizontally (29 Nov; fixes the one controller-caused episode seen in the stress tests, R_COMM 40 combined seed 44, 18.9 m → 22.9 m) | Seeds 0–19: 195 = 195/200; seeds 20–39: 190 vs 196/200 (new misses incl. a baseline run): it changes many normal trajectories near the GCS. Replaced by the narrow mode 2 (fixes list). | `UAVX_AVOIDGUARD=1` (not used) |
| Apron deadlock, stronger version (30 Nov): a UAV that has just taken off also keeps the apron until R_SAFE + 45 m from its pad, so no lander is cleared head-on at it | Also clears the 5 deadlocks, but it shifts every launch slightly, so every run changes: R_COMM 100 seeds 0–39 396 → 394/400 (report 199 → 204 s), fresh seeds 40–79 390 → 389/400; flips 11 lost / 8 won, mostly combined. Not needed: the breaker alone clears all 5. | `UAVX_APRONFIX=2` |
| Strip book passed UAV to UAV, so an out-of-range searcher learns a merged span from any UAV it meets (29 Nov) | Fixed none of the 12 failing runs: in those, nobody meets the searcher. | `UAVX_SPANGOSSIP` (off) |

## Stress tests: params.yaml changed (seeds 40–49, 100 runs per condition)

Each condition: seeds 40–49 × 10 categories = 100 runs, same seeds for both versions. "unsafe" = controller-caused
episodes below R_SAFE plus collisions. Merged = current defaults (12 m/s and every fix).

| Condition | Final submission: pass | sites | site→GCS | unsafe | min sep | **Merged**: pass | sites | site→GCS | unsafe | min sep |
|---|---|---|---|---|---|---|---|---|---|---|
| params.yaml as given (R_COMM 50, R_SAFE 20, 20 min) | 92/100 | 991/1000 | 292 s | 0 | 13.6 m | 100/100 | 1000/1000 | 208 s | 0 | 22.8 m |
| R_COMM 30 m | 48/100 | 918/1000 | 737 s | 6 | 18.3 m | 97/100 | 997/1000 | 238 s | 0 | 22.5 m |
| R_COMM 40 m | 86/100 | 982/1000 | 383 s | 0 | 12.8 m | 99/100 | 999/1000 | 212 s | 0 | 22.6 m |
| R_COMM 100 m | 91/100 | 991/1000 | 278 s | 1 | 13.6 m | 100/100 | 1000/1000 | 200 s | 0 | 23.4 m |
| R_SAFE 30 m | 96/100 | 996/1000 | 312 s | 0 | 17.8 m | 100/100 | 1000/1000 | 213 s | 0 | 32.7 m |
| T_MAX_BATTERY 15 min | 89/100 | 970/1000 | 297 s | 0 | 13.6 m | 99/100 | 999/1000 | 217 s | 0 | 22.8 m |
| T_MAX_BATTERY 30 min | 93/100 | 993/1000 | 278 s | 0 | 13.6 m | 100/100 | 1000/1000 | 207 s | 0 | 22.8 m |

Ahead or level in every condition, no unsafe episode on our side. With a 30 m radio the final-submission version's
delivery spots are out of range (reports only arrive when drones land); the merged version moves them closer
(`UAVX_MULEADAPT`). With R_SAFE 30 m the merged version keeps 32.7 m; the final-submission version comes to 17.8 m.

Result files: `results/org_categories_{r30_,r40_,r100_,}F_*.json` (final submission),
`results/org_categories_{finv (seeds 40–49),r30_V_rc30,r40_V_rc40,r100_V_rc100,V_rs30,V_b15,V_b30}.json` (merged).

## Robustness sweep: random params.yaml values (400 cases)

`tools/fuzz_params.py --cases 400 --seed 1`: each case draws R_COMM 20–120 m, R_SAFE 10–40 m and T_MAX_BATTERY
10–40 min at random, a random organiser category and a new world (seeds 1000–1399), and runs in its own process.
No case crashed or hung.

| Region | Cases | Safety violations | Pass | All landed | Sites | Closest approach |
|---|---|---|---|---|---|---|
| **R_COMM ≥ 30 m** (any R_SAFE 10–40, any battery 10–40 min) | 360 | **0** | 349 (96.9%) | 360 | 3589/3600 | ≥ R_SAFE + 0.8 m |
| &nbsp;&nbsp;R_COMM ≥ 30, R_SAFE ≥ 30 m | 119 | 0 | 118 | 119 | 1189/1190 | |
| &nbsp;&nbsp;R_COMM ≥ 30, battery ≤ 15 min | 65 | 0 | 65 | 65 | 650/650 | |
| R_COMM < 30 m | 40 | 6 | 16 | 28 | 331/400 | down to R_SAFE − 4.4 m |

Operating envelope: **R_COMM ≥ 30 m**. Below that the delivery slots cannot be both inside radio reach of the GCS
and clear of the pads and of each other (worst with a large R_SAFE), so reports arrive only when drones land and the
GCS area gets crowded. The sweep found one real gap inside the tested range, fixed (vertical safety net, R_SAFE 16 m);
most cases ran with that fix. This sweep ran at 10 m/s. Result file: `results/fuzz_29nov.jsonl`.

**Re-run at 12 m/s (current defaults) inside the envelope** (`--cases 200 --seed 2 --seed0 2000 --rcomm 30,120`):
200 cases, no crash, **0 safety violations**, 197/200 pass, 200/200 landed, 1995/2000 sites, site → GCS 220 s, closest approach ≥ R_SAFE + 1.3 m (R_SAFE ≥ 30 m: 62/64 pass). Result file: `results/fuzz12_29nov.jsonl`.

## Fresh seeds 40–79 (400 runs each, never used for tuning)

These 40 worlds were never used for tuning or for choosing between variants. Merged = current defaults.

| Metric | Final submission | **Merged** |
|---|---|---|
| Runs passing every check | 366/400 (91.5%) | **395/400 (98.8%)** |
| Sites found and reported | 3963/4000 | 3994/4000 |
| Site appears → report at GCS (mean) | 318 s | 217 s |
| Reports within 10 s of sending | 99.3% | 98.7% |
| Closest approach between any two UAVs | 9.2 m | 22.8 m |
| Safety violations / batteries depleted | 0 / 0 | 0 / 0 |

| Category | Final submission | **Merged** |
|---|---|---|
| baseline | 40 | 40 |
| uav_failure | 35 | **40** |
| double_failure | 33 | **40** |
| failsafe_failure | 35 | **40** |
| uav_radio_outage | 40 | 40 |
| swarm_blackout | 40 | 40 |
| gcs_blackout | 40 | 40 |
| packet_loss | 39 | **40** |
| battery_fault | 39 | **40** |
| combined | 25 | **35** |

Ahead in 6 categories, level in 4, behind in none (at 10 m/s, 390/400, it was behind by one run in the two blackout
categories on seed 78, pass starvation; at 12 m/s that run passes).

Result files: `results/org_categories_fin_friend.json` (final submission), `results/org_categories_finv.json` (merged;
at 10 m/s: `fin_ours.json`).

## Cruise speed

| Seeds 0–39 (400 runs) | 10 m/s | **12 m/s (default)** | 14 m/s |
|---|---|---|---|
| Runs passing every check | 391 | 392 | 397 |
| Site appears → report at GCS | ~250 s | ~207 s | ~179 s |
| Closest approach | 22.9 m | 22.8 m | 22.7 m |
| Safety violations / depleted batteries | 0 / 0 | 0 / 0 | 0 / 0 |

14 m/s is better again in this simulator, but the battery model charges per minute of flight (faster flight is free
here, not on a real airframe) and the camera sees each marker for fewer frames (~25–35 per pass at 10 Hz). The Gazebo
camera flyovers were measured at 8.5 m/s; confirm detection at 12 m/s there before the final run (`docs/UBUNTU_TODO.md`).
`UAVX_SPEED=10` restores the old speed. Files: `sp12`, `hsp12`, `sp14`, `hsp14`.

## Known limits

- **Report time (~207 s vs ~200 s for the best known team).** Most of it is waiting to be seen (a strip is 140 m × 970 m,
  one lap ~175 s at 12 m/s); ~57 s is carrying the report up to 1.1 km home.
- **A silent failure with no standby left** (both failures in a double/combined run): the strip waits for the GCS battery bound, up to ~15 min.
  The if-lost briefing only helps a neighbour that was in contact after the failed UAV became overdue; a neighbour that
  left earlier still learns of the merge at its next contact. Of the failures left (8 in 400 runs), the ones traced
  (double_failure 8, 33; combined 12, 15) are of this kind: a failsafe out of range that nobody heard, or a site
  that appeared in a strip merged into a neighbour that did not know yet.
- **Pass starvation:** a far searcher that finds a site, flies home with it and comes back re-enters the pass
  from its near end; if it keeps finding sites in that first stretch, the rest of the pass waits (fresh seed 78 at
  10 m/s: T8 unseen for 1000 s; it passes at 12 m/s). Resuming the pass where it was left (`UAVX_RESUME=1`) fixes this and gains 3 runs in 600, but
  45 more reports miss the 10 s rule, so it stays off (tried-and-rejected table).
- **Short radio under the new fence:** below R_COMM 32 m the only delivery slots in reach are on the apron itself, among the
  pads, so the apron gets crowded; R_COMM 30 is tested (195/200, no unsafe episode). Below 30 m is untested under the new
  fence (old fence, robustness sweep: 16/40 pass, 6 runs with a separation episode).
- **The apron is a 30 m × 42 m dead end:** with R_SAFE 20–30 m two UAVs at the same height cannot pass each other on it. The
  deadlock breaker (`UAVX_APRONFIX`) resolves a stall in about 15 s plus the detour; it acted in 2–11 runs per 100 in the
  tests above and every such run ended normally. Watch the first battery-swap wave in Gazebo.

## How to run

```
cd uavx_sim
python tools/org_categories.py --seeds 20                         # current defaults, seeds 0-19
python tools/org_categories.py --seeds 20 --seed0 20 --tag holdout
UAVX_RCOMM=30 python tools/org_categories.py --seeds 10 --seed0 40 --tag rc30
UAVX_RCOMM=50 python tools/org_categories.py --seeds 20 --tag n50              # R_COMM 50 (the old default)
python tools/targets.py results/org_categories.json results/org_categories_holdout.json
```
