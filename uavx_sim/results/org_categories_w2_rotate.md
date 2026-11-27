# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **9/10** | 99/100 | 264.9 | 22.97 | 0 | 0 / 0 | 10/10 | - | 6.8 | 16.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 290.3 | 23.0 | 0 | 0 / 0 | 10/10 | - | 6.5 | 14.1 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 305.0 | 23.13 | 0 | 0 / 0 | 10/10 | - | 6.2 | 13.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 280.5 | 22.96 | 0 | 0 / 0 | 10/10 | - | 6.6 | 14.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **9/10** | 99/100 | 258.0 | 22.97 | 0 | 0 / 0 | 10/10 | - | 7.0 | 16.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **9/10** | 99/100 | 274.4 | 22.96 | 0 | 0 / 0 | 10/10 | - | 6.9 | 16.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 286.9 | 23.03 | 0 | 0 / 0 | 10/10 | - | 7.1 | 16.7 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **9/10** | 99/100 | 260.5 | 22.91 | 0 | 0 / 0 | 10/10 | - | 6.9 | 16.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 281.1 | 22.97 | 0 | 0 / 0 | 10/10 | - | 6.9 | 16.6 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 281.2 | 23.12 | 0 | 0 / 0 | 10/10 | 370.7 | 7.3 | 18.2 |
| combined | all of the above in one run | **8/10** | 98/100 | 331.2 | 22.9 | 0 | 0 / 0 | 10/10 | 404.2 | 7.2 | 13.5 |

Failed runs: 6
- baseline seed 0: found (missed ['T8'])
- uav_radio_outage seed 0: found (missed ['T8'])
- swarm_blackout seed 0: found (missed ['T8'])
- packet_loss seed 0: found (missed ['T8'])
- combined seed 4: found (missed ['T9'])
- combined seed 6: found (missed ['T9'])
