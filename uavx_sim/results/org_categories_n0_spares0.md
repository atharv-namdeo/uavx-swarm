# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 223.1 | 23.13 | 0 | 0 / 0 | 20/20 | - | 8.8 | 17.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **15/20** | 192/200 | 267.6 | 21.35 | 0 | 0 / 0 | 20/20 | - | 8.4 | 16.6 |
| double_failure | two hard failures, 400 s and 700 s | **12/20** | 188/200 | 287.5 | 21.35 | 0 | 0 / 0 | 20/20 | - | 8.1 | 15.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **15/20** | 192/200 | 264.5 | 22.94 | 0 | 0 / 0 | 20/20 | - | 8.4 | 16.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 223.1 | 22.97 | 0 | 0 / 0 | 20/20 | - | 8.8 | 17.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 234.2 | 23.51 | 0 | 0 / 0 | 20/20 | - | 8.8 | 17.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 240.2 | 23.82 | 0 | 0 / 0 | 20/20 | - | 8.8 | 17.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 226.8 | 22.94 | 0 | 0 / 0 | 20/20 | - | 8.9 | 17.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 221.7 | 23.6 | 0 | 0 / 0 | 20/20 | - | 6.9 | 17.0 |
| combined | all of the above in one run | **12/20** | 187/200 | 299.3 | 21.8 | 0 | 0 / 0 | 20/20 | - | 8.2 | 15.6 |

Failed runs: 26
- uav_failure seed 0: found (missed ['T9'])
- uav_failure seed 9: found (missed ['T2'])
- uav_failure seed 11: found (missed ['T6', 'T7', 'T8'])
- uav_failure seed 12: found (missed ['T5', 'T9'])
- uav_failure seed 17: found (missed ['T5'])
- double_failure seed 0: found (missed ['T8', 'T9'])
- double_failure seed 3: found (missed ['T9'])
- double_failure seed 9: found (missed ['T2'])
- double_failure seed 11: found (missed ['T6', 'T7', 'T8'])
- double_failure seed 12: found (missed ['T5', 'T9'])
- double_failure seed 14: found (missed ['T10'])
- double_failure seed 17: found (missed ['T5'])
- double_failure seed 19: found (missed ['T10'])
- failsafe_failure seed 0: found (missed ['T9'])
- failsafe_failure seed 9: found (missed ['T2'])
- failsafe_failure seed 11: found (missed ['T6', 'T7', 'T8'])
- failsafe_failure seed 12: found (missed ['T5', 'T9'])
- failsafe_failure seed 17: found (missed ['T5'])
- combined seed 0: found (missed ['T9'])
- combined seed 3: found (missed ['T10'])
- combined seed 7: found (missed ['T10'])
- combined seed 9: found (missed ['T2', 'T7', 'T9'])
- combined seed 11: found (missed ['T6', 'T7', 'T8'])
- combined seed 12: found (missed ['T5', 'T9'])
- combined seed 17: found (missed ['T5'])
- combined seed 19: found (missed ['T10'])
