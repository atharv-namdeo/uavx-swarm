# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **19/20** | 199/200 | 229.6 | 23.08 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **18/20** | 198/200 | 256.2 | 23.08 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.0 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 288.0 | 22.98 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **18/20** | 198/200 | 248.4 | 23.08 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **19/20** | 199/200 | 231.7 | 23.08 | 0 | 0 / 0 | 20/20 | - | 7.4 | 19.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 243.6 | 23.08 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.5 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 247.0 | 23.08 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 228.2 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 238.2 | 23.08 | 0 | 0 / 0 | 20/20 | - | 6.7 | 19.9 |
| combined | all of the above in one run | **17/20** | 195/200 | 295.5 | 23.08 | 0 | 0 / 0 | 20/20 | - | 8.0 | 17.3 |

Failed runs: 10
- baseline seed 38: found (missed ['T10'])
- uav_failure seed 26: found (missed ['T9'])
- uav_failure seed 33: found (missed ['T8'])
- double_failure seed 33: found (missed ['T8'])
- failsafe_failure seed 26: found (missed ['T9'])
- failsafe_failure seed 33: found (missed ['T8'])
- uav_radio_outage seed 38: found (missed ['T10'])
- combined seed 25: found (missed ['T10'])
- combined seed 33: found (missed ['T10', 'T7', 'T8'])
- combined seed 37: found (missed ['T9'])
