# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 277.6 | 23.32 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 327.2 | 26.0 | 0 | 0 / 0 | 10/10 | - | 7.4 | 18.7 |
| double_failure | two hard failures, 400 s and 700 s | **8/10** | 98/100 | 348.9 | 30.74 | 0 | 0 / 0 | 10/10 | - | 6.9 | 17.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 322.8 | 23.38 | 0 | 0 / 0 | 10/10 | - | 7.4 | 18.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 275.8 | 24.65 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 284.5 | 23.05 | 0 | 0 / 0 | 10/10 | - | 8.0 | 24.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 294.5 | 23.0 | 0 | 0 / 0 | 10/10 | - | 8.0 | 23.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 275.3 | 23.39 | 0 | 0 / 0 | 10/10 | - | 7.8 | 24.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 276.7 | 22.98 | 0 | 0 / 0 | 10/10 | - | 7.0 | 23.9 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 277.9 | 23.47 | 0 | 0 / 0 | 10/10 | 151.0 | 8.2 | 23.5 |
| combined | all of the above in one run | **5/10** | 92/100 | 375.0 | 23.33 | 0 | 0 / 0 | 10/10 | 279.0 | 7.4 | 17.2 |

Failed runs: 7
- double_failure seed 2: found (missed ['T9'])
- double_failure seed 9: found (missed ['T8'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 2: found (missed ['T7', 'T9'])
- combined seed 3: found (missed ['T8'])
- combined seed 8: found (missed ['T7'])
- combined seed 9: found (missed ['T2', 'T8'])
