# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **8/10** | 98/100 | 322.7 | 10.99 | 0 | 0 / 0 | 10/10 | - | 8.6 | 18.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **6/10** | 96/100 | 339.1 | 10.99 | 0 | 0 / 0 | 9/10 | - | 8.0 | 16.6 |
| double_failure | two hard failures, 400 s and 700 s | **6/10** | 97/100 | 374.1 | 18.47 | 0 | 0 / 0 | 9/10 | - | 7.4 | 14.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **7/10** | 97/100 | 358.8 | 10.99 | 0 | 0 / 0 | 9/10 | - | 8.0 | 16.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **8/10** | 98/100 | 318.9 | 10.99 | 0 | 0 / 0 | 10/10 | - | 8.4 | 18.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 307.1 | 23.04 | 0 | 0 / 0 | 10/10 | - | 9.0 | 20.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 314.5 | 23.04 | 0 | 0 / 0 | 10/10 | - | 8.9 | 19.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **8/10** | 97/100 | 328.4 | 23.03 | 0 | 0 / 0 | 9/10 | - | 8.2 | 19.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **8/10** | 99/100 | 331.5 | 23.04 | 0 | 0 / 0 | 9/10 | - | 8.1 | 17.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **8/10** | 98/100 | 319.4 | 10.99 | 0 | 0 / 0 | 10/10 | 470.8 | 9.1 | 18.7 |
| combined | all of the above in one run | **7/10** | 95/100 | 341.4 | 15.2 | 0 | 0 / 0 | 9/10 | 775.8 | 8.3 | 14.8 |

Failed runs: 24
- baseline seed 2: found (missed ['T9'])
- baseline seed 8: found (missed ['T6'])
- uav_failure seed 0: found (missed ['T8'])
- uav_failure seed 4: landed
- uav_failure seed 6: found (missed ['T10'])
- uav_failure seed 8: found (missed ['T6', 'T8'])
- double_failure seed 1: landed
- double_failure seed 2: found (missed ['T9'])
- double_failure seed 3: found (missed ['T5'])
- double_failure seed 8: found (missed ['T8'])
- failsafe_failure seed 4: landed
- failsafe_failure seed 6: found (missed ['T10'])
- failsafe_failure seed 8: found (missed ['T6', 'T8'])
- uav_radio_outage seed 2: found (missed ['T9'])
- uav_radio_outage seed 8: found (missed ['T6'])
- packet_loss seed 0: found (missed ['T7', 'T8', 'T9'])
- packet_loss seed 4: landed
- battery_fault seed 4: landed
- battery_fault seed 8: found (missed ['T10'])
- new_priority_task seed 6: found (missed ['T8'])
- new_priority_task seed 8: found (missed ['T6'])
- combined seed 4: landed, found, priority (missed ['T10', 'T8'])
- combined seed 5: found, priority (missed ['T10'])
- combined seed 9: found (missed ['T10', 'T8'])
