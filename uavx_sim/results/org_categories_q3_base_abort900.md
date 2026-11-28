# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 263.3 | 27.32 | 0 | 0 / 0 | 20/20 | - | 7.7 | 24.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 291.3 | 28.77 | 0 | 0 / 0 | 20/20 | - | 7.4 | 18.5 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 326.2 | 22.97 | 0 | 0 / 0 | 20/20 | - | 6.9 | 17.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 288.2 | 28.77 | 0 | 0 / 0 | 20/20 | - | 7.4 | 18.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 263.7 | 27.32 | 0 | 0 / 0 | 20/20 | - | 7.7 | 24.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 274.7 | 27.31 | 0 | 0 / 0 | 20/20 | - | 7.6 | 23.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 276.8 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.7 | 23.4 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 264.1 | 24.28 | 0 | 0 / 0 | 20/20 | - | 7.6 | 23.7 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 260.9 | 23.12 | 0 | 0 / 0 | 20/20 | - | 6.8 | 23.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 267.7 | 27.32 | 0 | 0 / 0 | 20/20 | 156.4 | 8.0 | 23.0 |
| combined | all of the above in one run | **15/20** | 194/200 | 299.6 | 20.7 | 0 | 0 / 0 | 20/20 | 256.9 | 7.1 | 17.1 |

Failed runs: 5
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 6: found (missed ['T4'])
- combined seed 10: found (missed ['T10'])
- combined seed 12: found (missed ['T9'])
- combined seed 14: found (missed ['T9'])
