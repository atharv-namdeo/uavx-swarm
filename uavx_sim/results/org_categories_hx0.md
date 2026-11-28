# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 229.3 | 23.1 | 0 | 0 / 0 | 20/20 | - | 6.2 | 20.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 268.3 | 20.27 | 0 | 0 / 0 | 20/20 | - | 6.2 | 19.8 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 285.4 | 20.27 | 0 | 0 / 0 | 20/20 | - | 6.0 | 19.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 251.6 | 23.01 | 0 | 0 / 0 | 20/20 | - | 6.2 | 19.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 229.7 | 23.1 | 0 | 0 / 0 | 20/20 | - | 6.2 | 20.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 237.6 | 23.1 | 0 | 0 / 0 | 20/20 | - | 6.2 | 19.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 242.7 | 23.45 | 0 | 0 / 0 | 20/20 | - | 6.2 | 19.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 230.1 | 22.89 | 0 | 0 / 0 | 20/20 | - | 6.2 | 20.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 234.5 | 23.31 | 0 | 0 / 0 | 20/20 | - | 5.5 | 19.8 |
| combined | all of the above in one run | **13/20** | 193/200 | 315.5 | 20.27 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.4 |

Failed runs: 7
- combined seed 25: found (missed ['T10'])
- combined seed 27: found (missed ['T9'])
- combined seed 30: found (missed ['T8'])
- combined seed 33: found (missed ['T8'])
- combined seed 34: found (missed ['T8'])
- combined seed 35: found (missed ['T8'])
- combined seed 37: found (missed ['T10'])
