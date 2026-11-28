# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 229.7 | 25.33 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 251.0 | 16.78 | 0 | 0 / 0 | 20/20 | - | 7.3 | 17.7 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 198/200 | 281.2 | 16.78 | 0 | 0 / 0 | 20/20 | - | 6.9 | 16.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 244.2 | 22.97 | 0 | 0 / 0 | 20/20 | - | 7.3 | 17.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 229.6 | 25.33 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 235.9 | 25.18 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 241.9 | 24.88 | 0 | 0 / 0 | 20/20 | - | 7.0 | 18.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 230.2 | 23.42 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 229.8 | 23.14 | 0 | 0 / 0 | 20/20 | - | 6.4 | 18.6 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 228.7 | 25.19 | 0 | 0 / 0 | 20/20 | 158.6 | 7.4 | 18.4 |
| combined | all of the above in one run | **18/20** | 198/200 | 301.8 | 16.78 | 0 | 0 / 0 | 20/20 | 277.9 | 8.8 | 16.8 |

Failed runs: 3
- double_failure seed 16: found (missed ['T7', 'T9'])
- combined seed 9: found (missed ['T2'])
- combined seed 14: found (missed ['T9'])
