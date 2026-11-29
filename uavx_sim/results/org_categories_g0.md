# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 230.5 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 256.7 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.7 |
| double_failure | two hard failures, 400 s and 700 s | **18/20** | 198/200 | 263.7 | 23.7 | 0 | 0 / 0 | 20/20 | - | 7.3 | 18.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 252.4 | 23.05 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 228.0 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 241.2 | 24.51 | 0 | 0 / 0 | 20/20 | - | 8.2 | 20.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 246.1 | 23.57 | 0 | 0 / 0 | 20/20 | - | 7.8 | 20.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 226.6 | 22.99 | 0 | 0 / 0 | 20/20 | - | 7.0 | 18.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 227.7 | 23.02 | 0 | 0 / 0 | 20/20 | - | 6.7 | 20.0 |
| combined | all of the above in one run | **17/20** | 196/200 | 296.7 | 22.88 | 0 | 0 / 0 | 20/20 | - | 8.2 | 17.6 |

Failed runs: 5
- double_failure seed 8: found (missed ['T7'])
- double_failure seed 16: found (missed ['T8'])
- combined seed 9: found (missed ['T8'])
- combined seed 12: found (missed ['T7', 'T9'])
- combined seed 19: found (missed ['T10'])
