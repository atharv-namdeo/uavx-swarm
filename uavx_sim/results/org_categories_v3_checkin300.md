# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **6/10** | 93/100 | 340.0 | 25.38 | 0 | 0 / 0 | 10/10 | - | 5.6 | 43.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **3/10** | 87/100 | 347.1 | 24.52 | 0 | 0 / 0 | 10/10 | - | 5.2 | 43.1 |
| double_failure | two hard failures, 400 s and 700 s | **2/10** | 83/100 | 340.2 | 30.47 | 0 | 0 / 0 | 10/10 | - | 5.2 | 39.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **3/10** | 88/100 | 353.8 | 29.4 | 0 | 0 / 0 | 10/10 | - | 5.3 | 43.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **5/10** | 92/100 | 327.4 | 27.29 | 0 | 0 / 0 | 10/10 | - | 5.5 | 42.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **5/10** | 93/100 | 336.2 | 27.78 | 0 | 0 / 0 | 10/10 | - | 5.8 | 41.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **5/10** | 93/100 | 321.0 | 23.02 | 0 | 0 / 0 | 10/10 | - | 5.8 | 42.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **4/10** | 88/100 | 342.0 | 22.96 | 0 | 0 / 0 | 10/10 | - | 5.4 | 44.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **5/10** | 93/100 | 323.1 | 22.96 | 0 | 0 / 0 | 10/10 | - | 5.8 | 39.9 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **5/10** | 92/100 | 320.6 | 23.31 | 0 | 0 / 0 | 10/10 | 151.4 | 6.0 | 46.2 |
| combined | all of the above in one run | **0/10** | 81/100 | 413.6 | 23.18 | 0 | 0 / 0 | 10/10 | 210.7 | 6.3 | 42.9 |

Failed runs: 67
- baseline seed 0: found (missed ['T8', 'T9'])
- baseline seed 5: found (missed ['T10', 'T9'])
- baseline seed 7: found (missed ['T8', 'T9'])
- baseline seed 8: found (missed ['T6'])
- uav_failure seed 0: found (missed ['T7', 'T8', 'T9'])
- uav_failure seed 1: found (missed ['T10'])
- uav_failure seed 3: found (missed ['T9'])
- uav_failure seed 5: found (missed ['T10', 'T9'])
- uav_failure seed 7: found (missed ['T8'])
- uav_failure seed 8: found (missed ['T6', 'T7', 'T8'])
- uav_failure seed 9: found (missed ['T8', 'T9'])
- double_failure seed 0: found (missed ['T8', 'T9'])
- double_failure seed 1: found (missed ['T10', 'T7', 'T8'])
- double_failure seed 3: found (missed ['T9'])
- double_failure seed 5: found (missed ['T10', 'T9'])
- double_failure seed 6: found (missed ['T4', 'T8'])
- double_failure seed 7: found (missed ['T8'])
- double_failure seed 8: found (missed ['T10', 'T6', 'T7', 'T8'])
- double_failure seed 9: found (missed ['T8', 'T9'])
- failsafe_failure seed 0: found (missed ['T7', 'T8', 'T9'])
- failsafe_failure seed 1: found (missed ['T10'])
- failsafe_failure seed 3: found (missed ['T9'])
- failsafe_failure seed 5: found (missed ['T10', 'T9'])
- failsafe_failure seed 7: found (missed ['T8'])
- failsafe_failure seed 8: found (missed ['T1', 'T6'])
- failsafe_failure seed 9: found (missed ['T10', 'T9'])
- uav_radio_outage seed 0: found (missed ['T8', 'T9'])
- uav_radio_outage seed 5: found (missed ['T10', 'T9'])
- uav_radio_outage seed 7: found (missed ['T8', 'T9'])
- uav_radio_outage seed 8: found (missed ['T6'])
- uav_radio_outage seed 9: found (missed ['T9'])
- swarm_blackout seed 0: found (missed ['T8', 'T9'])
- swarm_blackout seed 5: found (missed ['T10'])
- swarm_blackout seed 7: found (missed ['T8', 'T9'])
- swarm_blackout seed 8: found (missed ['T6'])
- swarm_blackout seed 9: found (missed ['T2'])
- gcs_blackout seed 0: found (missed ['T8', 'T9'])
- gcs_blackout seed 5: found (missed ['T10', 'T9'])
- gcs_blackout seed 7: found (missed ['T8'])
- gcs_blackout seed 8: found (missed ['T6'])
- gcs_blackout seed 9: found (missed ['T2'])
- packet_loss seed 0: found (missed ['T8', 'T9'])
- packet_loss seed 1: found (missed ['T10'])
- packet_loss seed 2: found (missed ['T9'])
- packet_loss seed 5: found (missed ['T10', 'T9'])
- packet_loss seed 7: found (missed ['T8', 'T9'])
- packet_loss seed 8: found (missed ['T10', 'T6', 'T7', 'T8'])
- battery_fault seed 0: found (missed ['T8', 'T9'])
- battery_fault seed 5: found (missed ['T10'])
- battery_fault seed 7: found (missed ['T8'])
- battery_fault seed 8: found (missed ['T6', 'T8'])
- battery_fault seed 9: found (missed ['T8'])
- new_priority_task seed 0: found (missed ['T8'])
- new_priority_task seed 4: found (missed ['T10'])
- new_priority_task seed 5: found (missed ['T10'])
- new_priority_task seed 7: found (missed ['T8', 'T9'])
- new_priority_task seed 8: found (missed ['T6', 'T7', 'T8'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 1: found (missed ['T10', 'T7', 'T8'])
- combined seed 2: found (missed ['T10', 'T7', 'T9'])
- combined seed 3: found (missed ['T9'])
- combined seed 4: found (missed ['T10'])
- combined seed 5: found (missed ['T10'])
- combined seed 6: found (missed ['T4'])
- combined seed 7: found (missed ['T7', 'T8', 'T9'])
- combined seed 8: found (missed ['T6'])
- combined seed 9: found (missed ['T2', 'T8', 'T9'])
