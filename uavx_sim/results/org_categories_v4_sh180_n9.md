# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 9 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 291.1 | 23.02 | 0 | 0 / 0 | 10/10 | - | 8.4 | 28.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 266.3 | 23.06 | 0 | 0 / 0 | 10/10 | - | 7.8 | 25.8 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 296.5 | 23.02 | 0 | 0 / 0 | 10/10 | - | 7.5 | 21.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 278.7 | 23.06 | 0 | 0 / 0 | 10/10 | - | 7.8 | 25.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 285.6 | 23.4 | 0 | 0 / 0 | 10/10 | - | 8.0 | 27.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 287.1 | 23.0 | 0 | 0 / 0 | 10/10 | - | 8.3 | 27.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 303.0 | 22.99 | 0 | 0 / 0 | 10/10 | - | 8.4 | 27.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 285.9 | 23.23 | 0 | 0 / 0 | 10/10 | - | 8.3 | 27.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 278.2 | 23.12 | 0 | 0 / 0 | 10/10 | - | 7.8 | 27.1 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 284.1 | 22.98 | 0 | 0 / 0 | 10/10 | 156.6 | 8.7 | 28.0 |
| combined | all of the above in one run | **7/10** | 98/100 | 307.3 | 22.48 | 0 | 0 / 0 | 10/10 | 240.5 | 8.0 | 20.9 |

Failed runs: 3
- combined seed 0: found (missed ['T8'])
- combined seed 2: found (missed ['T9'])
- combined seed 3: priority
