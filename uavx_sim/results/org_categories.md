# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 281.9 | 22.99 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 312.0 | 30.77 | 0 | 0 / 0 | 10/10 | - | 7.4 | 18.8 |
| double_failure | two hard failures, 400 s and 700 s | **8/10** | 98/100 | 332.5 | 30.76 | 0 | 0 / 0 | 10/10 | - | 7.0 | 17.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 308.6 | 27.37 | 0 | 0 / 0 | 10/10 | - | 7.5 | 18.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 278.7 | 22.99 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 288.4 | 29.53 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 294.4 | 30.59 | 0 | 0 / 0 | 10/10 | - | 8.0 | 23.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 281.6 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.9 | 24.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 276.8 | 24.71 | 0 | 0 / 0 | 10/10 | - | 7.0 | 23.8 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 278.9 | 25.74 | 0 | 0 / 0 | 10/10 | 153.6 | 8.1 | 23.4 |
| combined | all of the above in one run | **8/10** | 97/100 | 361.2 | 13.58 | 0 | 0 / 0 | 10/10 | 275.0 | 7.4 | 17.3 |

Failed runs: 4
- double_failure seed 2: found (missed ['T9'])
- double_failure seed 9: found (missed ['T8'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 5: found (missed ['T10'])
