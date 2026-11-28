# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 232.3 | 22.95 | 0 | 0 / 0 | 20/20 | - | 6.9 | 19.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 258.8 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.6 |
| double_failure | two hard failures, 400 s and 700 s | **18/20** | 197/200 | 274.3 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **19/20** | 199/200 | 246.3 | 23.64 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 229.4 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 240.8 | 24.51 | 0 | 0 / 0 | 20/20 | - | 8.3 | 20.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 246.5 | 23.57 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 233.8 | 22.92 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 229.8 | 22.98 | 0 | 0 / 0 | 20/20 | - | 6.8 | 19.9 |
| combined | all of the above in one run | **16/20** | 191/200 | 285.2 | 23.41 | 0 | 0 / 0 | 20/20 | - | 8.1 | 17.9 |

Failed runs: 8
- uav_failure seed 6: found (missed ['T5'])
- double_failure seed 0: found (missed ['T8'])
- double_failure seed 11: found (missed ['T6', 'T8'])
- failsafe_failure seed 6: found (missed ['T5'])
- combined seed 9: found (missed ['T10', 'T2', 'T9'])
- combined seed 12: found (missed ['T7', 'T8', 'T9'])
- combined seed 15: found (missed ['T7', 'T9'])
- combined seed 19: found (missed ['T10'])
