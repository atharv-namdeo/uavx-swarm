# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 271.6 | 26.61 | 0 | 0 / 0 | 10/10 | - | 9.0 | 24.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 301.5 | 13.56 | 0 | 0 / 0 | 10/10 | - | 8.8 | 23.9 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 345.5 | 13.56 | 0 | 0 / 0 | 10/10 | - | 8.6 | 22.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 311.9 | 13.56 | 0 | 0 / 0 | 10/10 | - | 8.7 | 23.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 273.8 | 27.47 | 0 | 0 / 0 | 10/10 | - | 9.0 | 24.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 289.3 | 22.91 | 0 | 0 / 0 | 10/10 | - | 9.0 | 24.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 287.1 | 22.69 | 0 | 0 / 0 | 10/10 | - | 8.7 | 23.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 279.8 | 22.89 | 0 | 0 / 0 | 10/10 | - | 9.1 | 24.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 290.2 | 23.17 | 0 | 0 / 0 | 10/10 | - | 8.7 | 23.1 |
| combined | all of the above in one run | **0/10** | 71/100 | 315.7 | 13.56 | 0 | 0 / 0 | 10/10 | - | 5.6 | 50.3 |

Failed runs: 11
- uav_failure seed 49: found (missed ['T8'])
- combined seed 40: found (missed ['T10', 'T6', 'T7', 'T8'])
- combined seed 41: found (missed ['T10', 'T8'])
- combined seed 42: found (missed ['T5', 'T6', 'T7', 'T8', 'T9'])
- combined seed 43: found (missed ['T10', 'T6', 'T8', 'T9'])
- combined seed 44: found (missed ['T4'])
- combined seed 45: found (missed ['T10', 'T7'])
- combined seed 46: found (missed ['T10', 'T7', 'T9'])
- combined seed 47: found (missed ['T10', 'T5', 'T8', 'T9'])
- combined seed 48: found (missed ['T10', 'T9'])
- combined seed 49: found (missed ['T8', 'T9'])
