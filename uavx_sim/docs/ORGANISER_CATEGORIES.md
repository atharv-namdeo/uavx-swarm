# Organiser test categories: results and what changed (27 Nov 2026)

`python tools/org_categories.py` (add `--seeds N`, `--only a,b`, or `UAVX_RCOMM=100`)
runs every disturbance category the Stage 2 problem statement names, in the
organisers' world (`UAVX_PROFILE=stage2 UAVX_WORLD=organiser`, now the 1 km × 1 km
forest of commit `1c84ba1`). Results are written to `results/org_categories*.md|json`.

**These numbers are from our Python simulator.** The same swarm code now also flies in the
organisers' Gazebo sim (`gazebo/swarm_client.py`, see `docs/GAZEBO.md`), and the detection
model below was measured there.

## Pass rules (every run)

| Rule | Meaning |
|---|---|
| safe | 0 collisions, 0 controller-caused separation below **R_SAFE**, 0 geofence violations, 0 battery depletions |
| landed | every surviving UAV is back on its pad at the end |
| found | every one of the 10 sites is detected **and reported to the GCS** |
| priority | every new high-priority region is surveyed and its imagery is at the GCS |
| recovered | after a blackout, every surviving UAV is heard by the GCS again |

## Results: R_COMM 50 m (organiser default), R_SAFE 20 m, 20 min battery, 10 seeds

| Category | Disturbance | Pass | Sites found | Spawn → GCS (s) | Min sep (m) | Unsafe | Priority resp. (s) |
|---|---|---|---|---|---|---|---|
| baseline | none | **10/10** | 100/100 | 302 | 23.2 | 0 | |
| uav_failure | hard failure (motors + radio) at 400 s | **10/10** | 100/100 | 316 | 23.2 | 0 | |
| double_failure | two hard failures, 400 s + 700 s | **9/10** | 99/100 | 336 | 23.7 | 0 | |
| failsafe_failure | failure, radio still up | **10/10** | 100/100 | 314 | 23.2 | 0 | |
| uav_radio_outage | one radio down 120 s | **10/10** | 100/100 | 301 | 23.1 | 0 | |
| swarm_blackout | every UAV radio down 120 s | **9/10** | 99/100 | 305 | 30.3 | 0 | |
| gcs_blackout | GCS radio down 180 s | **8/10** | 98/100 | 297 | 23.1 | 0 | |
| packet_loss | +30 % loss 300–1500 s, +70 % for 120 s | **9/10** | 99/100 | 304 | 23.1 | 0 | |
| battery_fault | a UAV loses 40 % at once | **10/10** | 100/100 | 307 | 23.4 | 0 | |
| new_priority_task | 2 high-priority regions | **8/10** | 98/100 | 297 | 23.9 | 0 | 161 |
| combined | all nine disturbances in one run | 3/10 | 93/100 | 368 | 9.5 * | 0 | 259 |

\* below R_SAFE only while a failed UAV falls (a fault consequence); 0 controller-caused episodes.

Pads: the organisers' apron has 6 pads per row and further rows 6 m west (x = −606, −612, …),
as in the manifest of an 8-drone run. The Gazebo client reads every pad from the manifest.

Totals over 110 runs: **96 pass**, 1086/1100 sites found. Safety holds in every run: no collision, no
R_SAFE breach caused by the controller, no geofence violation, no depleted battery,
and every surviving UAV lands. Separation below 20 m happens only when a failed UAV
falls out of the sky (a fault consequence, not a controller decision). Every miss is
a site that was not found in time; none is a safety problem.

At R_COMM 100 m: 98/110 pass, reports about 10 % faster, priority response 147 s
(results/org_categories_r100.md).

Detection model: the organiser profile's detection curve (0.95 per detector run up to 30 m,
0.80 at 35 m) is our own detector measured in Gazebo: 30/30 hover frames at 15–30 m,
25/30 at 35 m, no false detections. That needs the plate-guided small-marker decoder
(`perception/small_marker.py`); plain OpenCV ArUco managed only 8/30 at 25 m and 0/30 at
30 m, which would have made the 22–28 m search altitude wrong.

Option `UAVX_SHADOW=300` (the idle standby also sweeps the strip of the longest-silent
searcher): 105/110 pass and 1095/1100 sites found, but priority response about 520 s.
It is off by default because new priority regions are scored explicitly.

### Before this work (same tool, 6 UAVs, first version of the 1 km profile, 5 seeds)

40/55 pass: separation breaches below R_SAFE in 6 categories, 8 battery depletions in the
combined runs (an apron deadlock), a dead lane left unsearched for about 15 min after
any failure, and new priority regions ignored entirely in search mode.

## What changed in the swarm logic

Everything is gated by the organiser profile; the Stage 1 configuration and all 87
tests are unchanged.

1. **Organiser world 1 km × 1 km**: forest ±500 m, GCS (−615, 0), pads at x = −606,
   y = −15 + 6 i, geofence x −640…500.
2. **params.yaml read at run time** (`config.load_params`, `$UAVX_PARAMS`, default
   `uavx_sim/params.yaml`, a copy of the organisers' `test/params.yaml`): R_SAFE,
   R_COMM and T_MAX_BATTERY drive separation, radio range and battery drain.
3. **R_SAFE separation assurance**: inside R_SAFE + 12 m no UAV closes in
   horizontally; both side-step to their right and move apart.
4. **Apron control**: the pads are 6 m apart (less than R_SAFE), so the GCS clears one
   UAV at a time to take off or land. Landings go first, nearest first. Returning UAVs
   wait at holding points spaced R_SAFE + 10 m apart, and the cleared UAV never yields.
5. **Battery failsafe**: a UAV that cannot reach home even on its reserve lands where it
   is (like ArduPilot FS_BATT Land) instead of flying until the battery is empty.
6. **Stable lanes**: the forest keeps fixed strips. A UAV presumed lost hands its strips
   to one neighbour (only that UAV needs to hear about it), and a UAV away for a swap keeps
   its strip. Re-dividing the whole area every time left far strips unsearched for many
   minutes.
7. **Presumed dead by battery, not by a timer**: a searcher out of range is normal with
   a 50 m radio. A UAV is presumed lost only once it would have had to land.
8. **Standby UAV on the pad** (8 UAVs = 7 searchers + 1 standby), always in GCS range:
   - it takes over a lost UAV's strips;
   - it relieves a searcher that comes home for a swap, and the returning UAV becomes
     the standby;
   - it answers new priority tasks at once. Priority response fell from about 370 s
     to about 160 s.
9. **Priority tasks in search mode**: each new high-priority region goes to the first
   reachable UAV with the energy for it. Before, these regions were registered and
   ignored.
10. **Stalest pass first**: after any interruption (carrying a report back, a priority
    task, a swap), a searcher flies the pass of its strip it saw longest ago.
11. **Mission end in the onboard plan**: searchers out of radio range go home on time
    (shared GPS clock). Before, the recall reached them only when they next came
    in range.
12. **Early battery swap before the last site appears** (250 s window before 30 min),
    so the fleet is on fresh batteries for the final sweep.
13. **Search altitude 22–28 m**: wider camera swath, same detection rate on the
    organisers' measured table.
14. **Disturbance injectors**: `blackout` (every UAV radio down), `gcs_blackout`, and
    `ber` with a duration (packet-loss window), alongside `fail`, `radio`,
    `battery_sag` and `new_poi`.

Configuration sweep behind the defaults (all 11 categories × 10 seeds, 110 runs):

| Setting | Pass | Sites found | Spawn → GCS (s) |
|---|---|---|---|
| 6 UAVs, no standby, 2300 s search (first version) | about 70 % | about 95 % | about 380 |
| 8 UAVs, 1 standby, no early swap | 90/110 | 1075/1100 | 312 |
| + early swap 400 s | 91/110 | 1078/1100 | 346 |
| **+ early swap 250 s (default)** | **99/110** | **1086/1100** | 329 |
| no early swap, 2700 s search | 101/110 | 1088/1100 | 319 |
| early swap 250 s, 2700 s search | 102/110 | 1091/1100 | 351 |

The 2700 s search is slightly better but adds about 13 min of wall time per Gazebo run
at 0.25 RTF, so the default stays at 2500 s (`UAVX_DURATION=2700` to change).

## Known limits (say these in the report)

- **Reports are not within 10 s.** With a 50 m radio and a 1 km forest, no fleet that
  fits on 24 pads keeps a live link to the far forest. A UAV carries each detection back
  into range of the GCS, so spawn → GCS is about 5 min and connectivity about 8 %. This is
  geometry, not a bug.
- **Detection to report depends on distance**: up to about 2 min for the far
  east strips.
- **The combined category** (nine disturbances in one 40-minute run) still misses about
  1 site in 10. The misses are sites detected by a UAV that then failed, and strips left
  uncovered between a hard failure and its presumption.
- **Battery swaps are assumed allowed**, at 60 s each. The organisers have not confirmed
  this (open question in UBUNTU_TODO §6).
- **8 UAVs in Gazebo**: RTF was 0.26 with 6 and 0.38 with 4, so expect about 0.2 with 8,
  or roughly 3.5 h of wall time per full mission. Use `UAVX_N=6 UAVX_SPARES=1` for faster
  development runs.
- The GCS's apron control uses positions of the UAVs on and above its own apron. The GCS
  sits on the apron, and in Gazebo this comes from each UAV's own MAVLink telemetry.
