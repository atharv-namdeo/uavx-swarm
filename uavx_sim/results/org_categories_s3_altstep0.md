# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 226.2 | 23.63 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 249.7 | 23.63 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.1 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 280.6 | 22.9 | 0 | 0 / 0 | 20/20 | - | 5.2 | 12.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 240.0 | 23.63 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 231.1 | 23.63 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 239.2 | 22.91 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 244.1 | 22.91 | 0 | 0 / 0 | 20/20 | - | 5.5 | 13.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 228.8 | 22.93 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 227.5 | 22.89 | 0 | 0 / 0 | 20/20 | - | 5.7 | 14.2 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 228.1 | 22.9 | 0 | 0 / 0 | 20/20 | 220.7 | 5.7 | 13.8 |
| combined | all of the above in one run | **16/20** | 196/200 | 275.4 | 22.9 | 0 | 0 / 0 | 20/20 | 330.7 | 6.5 | 13.3 |

Failed runs: 5
- double_failure seed 15: found (missed ['T10'])
- combined seed 8: found (missed ['T6'])
- combined seed 11: found (missed ['T10'])
- combined seed 12: found (missed ['T7'])
- combined seed 17: found (missed ['T10'])
