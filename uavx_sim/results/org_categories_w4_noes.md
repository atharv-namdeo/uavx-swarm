# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 281.9 | 22.99 | 0 | 0 / 0 | 10/10 | - | 7.7 | 24.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 302.6 | 23.39 | 0 | 0 / 0 | 10/10 | - | 6.8 | 18.3 |
| double_failure | two hard failures, 400 s and 700 s | **7/10** | 97/100 | 321.4 | 24.02 | 0 | 0 / 0 | 10/10 | - | 6.1 | 17.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 295.6 | 23.39 | 0 | 0 / 0 | 10/10 | - | 6.8 | 18.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 282.1 | 22.96 | 0 | 0 / 0 | 10/10 | - | 7.7 | 24.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 293.2 | 23.0 | 0 | 0 / 0 | 10/10 | - | 7.7 | 24.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 296.4 | 26.1 | 0 | 0 / 0 | 10/10 | - | 7.9 | 23.7 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 281.7 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 278.4 | 24.71 | 0 | 0 / 0 | 10/10 | - | 6.1 | 22.7 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 282.1 | 22.94 | 0 | 0 / 0 | 10/10 | 153.6 | 8.1 | 23.3 |
| combined | all of the above in one run | **5/10** | 93/100 | 328.7 | 13.58 | 0 | 0 / 0 | 10/10 | 292.8 | 7.1 | 17.3 |

Failed runs: 10
- uav_failure seed 5: found (missed ['T10'])
- double_failure seed 1: found (missed ['T8'])
- double_failure seed 5: found (missed ['T9'])
- double_failure seed 9: found (missed ['T8'])
- failsafe_failure seed 5: found (missed ['T10'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 1: found (missed ['T8'])
- combined seed 5: found (missed ['T10', 'T9'])
- combined seed 6: found (missed ['T4'])
- combined seed 8: found (missed ['T7'])
