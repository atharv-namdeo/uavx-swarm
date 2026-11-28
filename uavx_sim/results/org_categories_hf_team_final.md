# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 297.8 | 23.16 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **17/20** | 195/200 | 326.4 | 17.65 | 0 | 0 / 0 | 20/20 | - | 7.7 | 19.9 |
| double_failure | two hard failures, 400 s and 700 s | **14/20** | 192/200 | 335.8 | 17.65 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **16/20** | 194/200 | 312.7 | 19.45 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 291.0 | 22.93 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 293.1 | 22.96 | 0 | 0 / 0 | 20/20 | - | 8.1 | 20.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 306.6 | 23.01 | 0 | 0 / 0 | 20/20 | - | 8.2 | 21.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 294.5 | 23.1 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 277.8 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.5 | 20.5 |
| combined | all of the above in one run | **15/20** | 193/200 | 363.7 | 10.89 | 0 | 0 / 0 | 20/20 | - | 7.5 | 16.7 |

Failed runs: 18
- uav_failure seed 26: found (missed ['T9'])
- uav_failure seed 33: found (missed ['T10'])
- uav_failure seed 38: found (missed ['T10', 'T2', 'T4'])
- double_failure seed 23: found (missed ['T7'])
- double_failure seed 26: found (missed ['T9'])
- double_failure seed 27: found (missed ['T9'])
- double_failure seed 33: found (missed ['T7'])
- double_failure seed 34: found (missed ['T9'])
- double_failure seed 38: found (missed ['T2', 'T4', 'T5'])
- failsafe_failure seed 26: found (missed ['T9'])
- failsafe_failure seed 33: found (missed ['T7'])
- failsafe_failure seed 37: found (missed ['T9'])
- failsafe_failure seed 38: found (missed ['T10', 'T2', 'T4'])
- combined seed 23: found (missed ['T9'])
- combined seed 30: found (missed ['T8'])
- combined seed 34: found (missed ['T10', 'T9'])
- combined seed 35: found (missed ['T6', 'T8'])
- combined seed 38: found (missed ['T10'])
