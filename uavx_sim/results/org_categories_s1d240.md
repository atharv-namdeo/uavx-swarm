# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 393.4 | 25.73 | 0 | 0 / 0 | 20/20 | - | 6.8 | 18.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 456.2 | 25.46 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.5 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 482.2 | 23.0 | 0 | 0 / 0 | 20/20 | - | 7.0 | 17.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 447.4 | 14.77 | 0 | 0 / 0 | 20/20 | - | 7.0 | 18.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 395.3 | 25.73 | 0 | 0 / 0 | 20/20 | - | 6.9 | 19.0 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 405.0 | 25.32 | 0 | 0 / 0 | 20/20 | - | 7.7 | 19.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 420.4 | 24.72 | 0 | 0 / 0 | 20/20 | - | 8.0 | 19.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 393.1 | 22.99 | 0 | 0 / 0 | 20/20 | - | 6.9 | 18.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 394.4 | 23.07 | 0 | 0 / 0 | 20/20 | - | 6.8 | 19.6 |
| combined | all of the above in one run | **11/20** | 191/200 | 477.5 | 22.45 | 0 | 0 / 0 | 20/20 | - | 7.6 | 17.8 |

Failed runs: 10
- double_failure seed 11: found (missed ['T8'])
- combined seed 0: found (missed ['T8'])
- combined seed 4: found (missed ['T10'])
- combined seed 5: found (missed ['T3'])
- combined seed 8: found (missed ['T8'])
- combined seed 9: found (missed ['T10'])
- combined seed 11: found (missed ['T8'])
- combined seed 12: found (missed ['T7'])
- combined seed 16: found (missed ['T10'])
- combined seed 19: found (missed ['T10'])
