# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **19/20** | 199/200 | 226.3 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **18/20** | 198/200 | 264.0 | 14.38 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.3 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 271.4 | 14.38 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 257.9 | 22.92 | 0 | 0 / 0 | 20/20 | - | 7.5 | 18.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **19/20** | 199/200 | 229.0 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **19/20** | 199/200 | 241.4 | 23.45 | 0 | 0 / 0 | 20/20 | - | 8.1 | 20.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 245.3 | 22.99 | 0 | 0 / 0 | 20/20 | - | 8.6 | 20.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **19/20** | 199/200 | 228.3 | 22.9 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 228.9 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.2 | 20.7 |
| combined | all of the above in one run | **15/20** | 192/200 | 288.1 | 20.88 | 0 | 0 / 0 | 20/20 | - | 7.9 | 18.3 |

Failed runs: 11
- baseline seed 18: found (missed ['T10'])
- uav_failure seed 16: found (missed ['T9'])
- uav_failure seed 18: found (missed ['T10'])
- uav_radio_outage seed 18: found (missed ['T10'])
- swarm_blackout seed 18: found (missed ['T10'])
- packet_loss seed 18: found (missed ['T10'])
- combined seed 6: found (missed ['T4', 'T8'])
- combined seed 9: found (missed ['T2', 'T7', 'T9'])
- combined seed 11: found (missed ['T8'])
- combined seed 16: found (missed ['T7'])
- combined seed 17: found (missed ['T10'])
