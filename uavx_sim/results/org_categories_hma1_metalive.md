# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 226.9 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 257.1 | 20.18 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.4 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 285.1 | 20.18 | 0 | 0 / 0 | 20/20 | - | 7.3 | 18.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **18/20** | 198/200 | 252.3 | 23.01 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 227.4 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 240.2 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 251.0 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.7 | 19.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 227.6 | 23.01 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 232.6 | 23.03 | 0 | 0 / 0 | 20/20 | - | 6.8 | 20.0 |
| combined | all of the above in one run | **17/20** | 197/200 | 296.6 | 15.96 | 0 | 0 / 0 | 20/20 | - | 7.8 | 17.7 |

Failed runs: 7
- uav_failure seed 33: found (missed ['T7'])
- double_failure seed 33: found (missed ['T7'])
- failsafe_failure seed 31: found (missed ['T10'])
- failsafe_failure seed 33: found (missed ['T7'])
- combined seed 27: found (missed ['T8'])
- combined seed 35: found (missed ['T10'])
- combined seed 37: found (missed ['T9'])
