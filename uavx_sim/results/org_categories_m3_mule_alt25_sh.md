# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 294.9 | 22.96 | 0 | 0 / 0 | 10/10 | - | 8.8 | 19.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 272.0 | 22.97 | 0 | 0 / 0 | 10/10 | - | 8.5 | 17.4 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 294.7 | 11.82 | 0 | 0 / 0 | 10/10 | - | 7.8 | 15.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 278.9 | 22.97 | 0 | 0 / 0 | 10/10 | - | 8.3 | 16.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 281.9 | 22.94 | 0 | 0 / 0 | 10/10 | - | 8.9 | 19.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 274.1 | 26.54 | 0 | 0 / 0 | 10/10 | - | 8.9 | 19.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 284.3 | 22.05 | 0 | 0 / 0 | 10/10 | - | 9.1 | 20.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 289.6 | 26.52 | 0 | 0 / 0 | 10/10 | - | 8.9 | 19.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 271.9 | 22.94 | 0 | 0 / 0 | 10/10 | - | 8.5 | 19.2 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 282.4 | 22.96 | 0 | 0 / 0 | 10/10 | 204.1 | 8.8 | 19.4 |
| combined | all of the above in one run | **8/10** | 97/100 | 291.7 | 13.86 | 0 | 0 / 0 | 10/10 | 321.1 | 8.2 | 14.7 |

Failed runs: 3
- failsafe_failure seed 2: found (missed ['T9'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 5: found (missed ['T10'])
