# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 228.5 | 22.92 | 0 | 0 / 0 | 20/20 | - | 8.2 | 25.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 259.6 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.1 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 286.6 | 22.93 | 0 | 0 / 0 | 20/20 | - | 6.7 | 17.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 248.0 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.3 | 18.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 228.9 | 23.15 | 0 | 0 / 0 | 20/20 | - | 8.2 | 25.1 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 237.5 | 23.18 | 0 | 0 / 0 | 20/20 | - | 8.2 | 24.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 243.4 | 23.17 | 0 | 0 / 0 | 20/20 | - | 8.2 | 24.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 227.0 | 23.12 | 0 | 0 / 0 | 20/20 | - | 8.1 | 24.4 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 223.1 | 24.09 | 0 | 0 / 0 | 20/20 | - | 6.3 | 23.2 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 226.8 | 23.17 | 0 | 0 / 0 | 20/20 | 162.8 | 8.6 | 23.8 |
| combined | all of the above in one run | **14/20** | 193/200 | 277.4 | 23.21 | 0 | 0 / 0 | 20/20 | 270.0 | 7.9 | 17.9 |

Failed runs: 7
- double_failure seed 0: found (missed ['T8'])
- combined seed 0: found (missed ['T8'])
- combined seed 6: found (missed ['T4', 'T8'])
- combined seed 9: found (missed ['T2'])
- combined seed 12: found (missed ['T9'])
- combined seed 14: found (missed ['T9'])
- combined seed 17: found (missed ['T9'])
