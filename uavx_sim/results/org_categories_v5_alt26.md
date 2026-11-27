# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 288.6 | 23.4 | 0 | 0 / 0 | 10/10 | - | 8.6 | 25.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 320.6 | 22.98 | 0 | 0 / 0 | 10/10 | - | 8.2 | 19.5 |
| double_failure | two hard failures, 400 s and 700 s | **8/10** | 98/100 | 340.8 | 22.96 | 0 | 0 / 0 | 10/10 | - | 7.7 | 18.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 318.7 | 22.74 | 0 | 0 / 0 | 10/10 | - | 8.3 | 19.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 290.9 | 24.61 | 0 | 0 / 0 | 10/10 | - | 8.6 | 25.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 290.2 | 24.61 | 0 | 0 / 0 | 10/10 | - | 8.6 | 25.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 296.2 | 25.99 | 0 | 0 / 0 | 10/10 | - | 8.7 | 24.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 293.1 | 22.98 | 0 | 0 / 0 | 10/10 | - | 8.7 | 25.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 291.2 | 23.02 | 0 | 0 / 0 | 10/10 | - | 7.6 | 24.8 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 301.6 | 23.38 | 0 | 0 / 0 | 10/10 | 473.6 | 9.9 | 22.7 |
| combined | all of the above in one run | **6/10** | 96/100 | 360.0 | 9.47 | 0 | 0 / 0 | 10/10 | 558.9 | 9.4 | 17.4 |

Failed runs: 6
- double_failure seed 0: found (missed ['T8'])
- double_failure seed 2: found (missed ['T9'])
- combined seed 0: found (missed ['T8'])
- combined seed 2: found (missed ['T9'])
- combined seed 5: found (missed ['T10'])
- combined seed 8: found (missed ['T10'])
