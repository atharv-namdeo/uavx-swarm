# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 273.8 | 23.39 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 271.1 | 23.63 | 0 | 0 / 0 | 10/10 | - | 7.5 | 18.9 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 285.7 | 30.72 | 0 | 0 / 0 | 10/10 | - | 7.2 | 18.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 268.3 | 17.94 | 0 | 0 / 0 | 10/10 | - | 7.5 | 18.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 268.5 | 23.45 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 267.9 | 23.45 | 0 | 0 / 0 | 10/10 | - | 7.9 | 24.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 270.8 | 26.6 | 0 | 0 / 0 | 10/10 | - | 7.9 | 23.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 260.6 | 23.37 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 267.1 | 23.5 | 0 | 0 / 0 | 10/10 | - | 7.0 | 23.8 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 268.1 | 25.8 | 0 | 0 / 0 | 10/10 | 161.7 | 8.1 | 23.4 |
| combined | all of the above in one run | **3/10** | 93/100 | 310.6 | 21.1 | 0 | 0 / 0 | 10/10 | 248.7 | 7.7 | 17.4 |

Failed runs: 8
- double_failure seed 14: found (missed ['T10'])
- combined seed 10: found (missed ['T10'])
- combined seed 12: found (missed ['T10'])
- combined seed 13: found (missed ['T8'])
- combined seed 14: found (missed ['T9'])
- combined seed 15: found (missed ['T8'])
- combined seed 16: found (missed ['T10'])
- combined seed 19: found (missed ['T10'])
