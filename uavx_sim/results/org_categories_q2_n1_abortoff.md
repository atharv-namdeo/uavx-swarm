# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 224.2 | 22.96 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 239.5 | 22.97 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.2 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 261.4 | 24.09 | 0 | 0 / 0 | 20/20 | - | 5.2 | 12.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 233.6 | 22.94 | 0 | 0 / 0 | 20/20 | - | 5.5 | 13.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 226.6 | 22.99 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 237.4 | 24.09 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 244.8 | 24.09 | 0 | 0 / 0 | 20/20 | - | 5.5 | 13.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 224.4 | 22.92 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 227.1 | 22.97 | 0 | 0 / 0 | 20/20 | - | 5.6 | 13.9 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 229.9 | 22.91 | 0 | 0 / 0 | 20/20 | 253.7 | 5.8 | 14.3 |
| combined | all of the above in one run | **15/20** | 198/200 | 290.3 | 23.02 | 0 | 0 / 0 | 20/20 | 352.8 | 6.5 | 13.9 |

Failed runs: 6
- double_failure seed 15: found (missed ['T10'])
- combined seed 3: found (missed ['T9'])
- combined seed 5: priority
- combined seed 11: priority
- combined seed 13: found, priority (missed ['T9'])
- combined seed 16: priority
