# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 223.2 | 23.73 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 240.9 | 22.97 | 0 | 0 / 0 | 20/20 | - | 5.3 | 13.3 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 262.4 | 24.09 | 0 | 0 / 0 | 20/20 | - | 5.2 | 12.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 234.1 | 22.94 | 0 | 0 / 0 | 20/20 | - | 5.5 | 13.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 228.0 | 23.42 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 236.9 | 23.48 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 246.8 | 22.97 | 0 | 0 / 0 | 20/20 | - | 5.5 | 13.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 226.9 | 22.93 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 225.4 | 22.97 | 0 | 0 / 0 | 20/20 | - | 5.6 | 14.0 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 229.5 | 23.28 | 0 | 0 / 0 | 20/20 | 251.7 | 5.9 | 14.3 |
| combined | all of the above in one run | **16/20** | 198/200 | 289.7 | 22.94 | 0 | 0 / 0 | 20/20 | 351.6 | 6.4 | 13.7 |

Failed runs: 5
- double_failure seed 15: found (missed ['T10'])
- combined seed 3: found (missed ['T9'])
- combined seed 11: priority
- combined seed 13: found, priority (missed ['T9'])
- combined seed 16: priority
