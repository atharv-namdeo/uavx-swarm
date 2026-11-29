# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **19/20** | 199/200 | 229.3 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 261.0 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.1 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 290.4 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 253.3 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **19/20** | 199/200 | 230.2 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 239.4 | 23.03 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.5 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 250.7 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **19/20** | 199/200 | 229.4 | 22.98 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 240.6 | 22.93 | 0 | 0 / 0 | 20/20 | - | 6.6 | 19.3 |
| combined | all of the above in one run | **17/20** | 195/200 | 300.6 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.9 | 17.6 |

Failed runs: 7
- baseline seed 34: found (missed ['T10'])
- double_failure seed 33: found (missed ['T8'])
- uav_radio_outage seed 34: found (missed ['T10'])
- packet_loss seed 34: found (missed ['T10'])
- combined seed 25: found (missed ['T10'])
- combined seed 33: found (missed ['T10', 'T7', 'T8'])
- combined seed 37: found (missed ['T9'])
