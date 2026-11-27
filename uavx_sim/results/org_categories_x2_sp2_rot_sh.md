# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 327.3 | 22.95 | 0 | 0 / 0 | 10/10 | - | 4.9 | 19.9 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 360.9 | 14.8 | 0 | 0 / 0 | 10/10 | - | 4.9 | 18.2 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 370.2 | 14.8 | 0 | 0 / 0 | 10/10 | - | 4.9 | 16.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 371.9 | 22.95 | 0 | 0 / 0 | 10/10 | - | 4.8 | 18.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 340.5 | 22.96 | 0 | 0 / 0 | 10/10 | - | 4.9 | 19.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 317.5 | 23.12 | 0 | 0 / 0 | 10/10 | - | 4.9 | 19.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 332.2 | 22.95 | 0 | 0 / 0 | 10/10 | - | 4.9 | 18.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 329.9 | 22.97 | 0 | 0 / 0 | 10/10 | - | 5.0 | 19.7 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 326.7 | 22.93 | 0 | 0 / 0 | 10/10 | - | 4.8 | 19.3 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **9/10** | 99/100 | 320.8 | 22.92 | 0 | 0 / 0 | 10/10 | 156.3 | 5.2 | 19.6 |
| combined | all of the above in one run | **8/10** | 98/100 | 391.1 | 14.8 | 0 | 0 / 0 | 10/10 | 346.7 | 6.4 | 16.9 |

Failed runs: 4
- double_failure seed 2: found (missed ['T9'])
- new_priority_task seed 1: found (missed ['T10'])
- combined seed 0: found (missed ['T8'])
- combined seed 2: found (missed ['T9'])
