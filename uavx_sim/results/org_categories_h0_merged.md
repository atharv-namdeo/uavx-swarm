# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 227.6 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 267.9 | 20.18 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.2 |
| double_failure | two hard failures, 400 s and 700 s | **18/20** | 198/200 | 305.6 | 20.18 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 254.6 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 229.5 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 238.5 | 23.03 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.5 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 250.6 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 227.5 | 22.98 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 237.2 | 23.03 | 0 | 0 / 0 | 20/20 | - | 6.7 | 19.9 |
| combined | all of the above in one run | **13/20** | 191/200 | 296.3 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.9 | 17.7 |

Failed runs: 9
- double_failure seed 33: found (missed ['T10'])
- double_failure seed 39: found (missed ['T7'])
- combined seed 25: found (missed ['T10'])
- combined seed 27: found (missed ['T8'])
- combined seed 30: found (missed ['T3'])
- combined seed 33: found (missed ['T10', 'T7', 'T8'])
- combined seed 35: found (missed ['T10'])
- combined seed 37: found (missed ['T9'])
- combined seed 39: found (missed ['T7'])
