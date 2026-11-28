# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 225.0 | 23.42 | 0 | 0 / 0 | 20/20 | - | 6.5 | 19.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 247.5 | 23.41 | 0 | 0 / 0 | 20/20 | - | 6.8 | 17.2 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 271.7 | 23.28 | 0 | 0 / 0 | 20/20 | - | 6.5 | 16.4 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 243.1 | 23.41 | 0 | 0 / 0 | 20/20 | - | 6.8 | 17.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 225.4 | 23.42 | 0 | 0 / 0 | 20/20 | - | 6.5 | 19.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 228.5 | 23.25 | 0 | 0 / 0 | 20/20 | - | 6.5 | 18.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 237.0 | 23.67 | 0 | 0 / 0 | 20/20 | - | 6.5 | 18.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 223.4 | 25.16 | 0 | 0 / 0 | 20/20 | - | 6.6 | 18.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 219.5 | 23.15 | 0 | 0 / 0 | 20/20 | - | 6.0 | 18.2 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 226.2 | 23.26 | 0 | 0 / 0 | 20/20 | 158.3 | 6.9 | 18.0 |
| combined | all of the above in one run | **17/20** | 197/200 | 291.7 | 23.12 | 0 | 0 / 0 | 20/20 | 303.6 | 8.5 | 16.4 |

Failed runs: 4
- double_failure seed 16: found (missed ['T9'])
- combined seed 1: found (missed ['T10'])
- combined seed 13: found (missed ['T9'])
- combined seed 14: found (missed ['T9'])
