# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 290.8 | 22.69 | 0 | 0 / 0 | 10/10 | - | 9.1 | 26.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 334.9 | 22.98 | 0 | 0 / 0 | 10/10 | - | 8.7 | 20.4 |
| double_failure | two hard failures, 400 s and 700 s | **7/10** | 97/100 | 343.0 | 22.94 | 0 | 0 / 0 | 10/10 | - | 8.1 | 18.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 327.0 | 22.98 | 0 | 0 / 0 | 10/10 | - | 8.5 | 20.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 288.8 | 22.69 | 0 | 0 / 0 | 10/10 | - | 9.1 | 26.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 299.7 | 22.69 | 0 | 0 / 0 | 10/10 | - | 9.1 | 25.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 303.8 | 22.69 | 0 | 0 / 0 | 10/10 | - | 9.2 | 25.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 295.3 | 22.64 | 0 | 0 / 0 | 10/10 | - | 9.2 | 25.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **9/10** | 99/100 | 273.0 | 22.94 | 0 | 0 / 0 | 10/10 | - | 8.1 | 25.4 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 282.8 | 22.94 | 0 | 0 / 0 | 10/10 | 457.0 | 10.0 | 23.8 |
| combined | all of the above in one run | **8/10** | 98/100 | 387.4 | 18.88 | 0 | 0 / 0 | 10/10 | 557.0 | 9.9 | 18.1 |

Failed runs: 6
- double_failure seed 0: found (missed ['T8'])
- double_failure seed 2: found (missed ['T9'])
- double_failure seed 9: found (missed ['T10'])
- battery_fault seed 9: found (missed ['T2'])
- combined seed 0: found (missed ['T8'])
- combined seed 6: found (missed ['T4'])
