# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 270.5 | 22.95 | 0 | 0 / 0 | 10/10 | - | 8.3 | 25.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 319.8 | 22.97 | 0 | 0 / 0 | 10/10 | - | 7.8 | 19.2 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 343.5 | 22.96 | 0 | 0 / 0 | 10/10 | - | 7.3 | 18.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 310.5 | 21.17 | 0 | 0 / 0 | 10/10 | - | 7.8 | 19.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 270.8 | 22.97 | 0 | 0 / 0 | 10/10 | - | 8.4 | 25.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 279.9 | 27.79 | 0 | 0 / 0 | 10/10 | - | 8.4 | 25.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 285.3 | 21.74 | 0 | 0 / 0 | 10/10 | - | 8.5 | 24.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 270.2 | 22.95 | 0 | 0 / 0 | 10/10 | - | 8.2 | 25.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 272.0 | 23.17 | 0 | 0 / 0 | 10/10 | - | 7.4 | 24.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 269.2 | 23.01 | 0 | 0 / 0 | 10/10 | 154.5 | 8.7 | 24.3 |
| combined | all of the above in one run | **5/10** | 95/100 | 329.2 | 20.09 | 0 | 0 / 0 | 10/10 | 260.5 | 8.0 | 17.9 |

Failed runs: 6
- double_failure seed 2: found (missed ['T9'])
- combined seed 0: found (missed ['T8'])
- combined seed 2: found (missed ['T7'])
- combined seed 3: found (missed ['T8'])
- combined seed 6: found (missed ['T4'])
- combined seed 8: found (missed ['T7'])
