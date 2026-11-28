# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 279.7 | 23.43 | 0 | 0 / 0 | 10/10 | - | 5.6 | 15.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 284.4 | 13.56 | 0 | 0 / 0 | 10/10 | - | 5.3 | 14.6 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 314.7 | 13.56 | 0 | 0 / 0 | 10/10 | - | 5.2 | 14.4 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 283.7 | 13.56 | 0 | 0 / 0 | 10/10 | - | 5.5 | 14.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 272.4 | 23.43 | 0 | 0 / 0 | 10/10 | - | 5.6 | 15.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 266.9 | 27.82 | 0 | 0 / 0 | 10/10 | - | 5.5 | 15.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 262.2 | 22.96 | 0 | 0 / 0 | 10/10 | - | 5.6 | 15.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 273.8 | 23.22 | 0 | 0 / 0 | 10/10 | - | 5.7 | 15.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 272.5 | 22.89 | 0 | 0 / 0 | 10/10 | - | 5.6 | 15.9 |
| combined | all of the above in one run | **6/10** | 96/100 | 270.4 | 13.56 | 0 | 0 / 0 | 10/10 | - | 5.1 | 12.8 |

Failed runs: 7
- uav_failure seed 41: found (missed ['T8'])
- double_failure seed 41: found (missed ['T8'])
- failsafe_failure seed 41: found (missed ['T7'])
- combined seed 41: found (missed ['T8'])
- combined seed 43: found (missed ['T8'])
- combined seed 45: found (missed ['T10'])
- combined seed 47: found (missed ['T10'])
