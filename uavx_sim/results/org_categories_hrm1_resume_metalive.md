# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 224.5 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.4 | 20.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 281.5 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.4 |
| double_failure | two hard failures, 400 s and 700 s | **16/20** | 195/200 | 302.2 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.5 | 18.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **19/20** | 199/200 | 263.7 | 22.9 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 226.3 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.4 | 20.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 227.5 | 27.74 | 0 | 0 / 0 | 20/20 | - | 7.7 | 20.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 235.6 | 23.13 | 0 | 0 / 0 | 20/20 | - | 7.8 | 20.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **19/20** | 199/200 | 225.3 | 23.57 | 0 | 0 / 0 | 20/20 | - | 7.4 | 19.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 224.6 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.0 | 20.2 |
| combined | all of the above in one run | **15/20** | 194/200 | 315.5 | 22.94 | 0 | 0 / 0 | 20/20 | - | 7.5 | 18.1 |

Failed runs: 12
- uav_failure seed 33: found (missed ['T7'])
- double_failure seed 23: found (missed ['T7'])
- double_failure seed 25: found (missed ['T2'])
- double_failure seed 33: found (missed ['T7'])
- double_failure seed 39: found (missed ['T5', 'T7'])
- failsafe_failure seed 33: found (missed ['T7'])
- packet_loss seed 34: found (missed ['T10'])
- combined seed 23: found (missed ['T7'])
- combined seed 29: found (missed ['T9'])
- combined seed 30: found (missed ['T8'])
- combined seed 37: found (missed ['T9'])
- combined seed 39: found (missed ['T5', 'T7'])
