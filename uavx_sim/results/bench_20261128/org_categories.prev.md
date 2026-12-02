# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 276.4 | 22.93 | 0 | 0 / 0 | 10/10 | - | 8.1 | 18.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 294.3 | 23.23 | 0 | 0 / 0 | 10/10 | - | 7.7 | 15.8 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 301.7 | 20.5 | 0 | 0 / 0 | 10/10 | - | 7.2 | 14.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 296.0 | 24.19 | 0 | 0 / 0 | 10/10 | - | 7.6 | 15.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 297.2 | 22.93 | 0 | 0 / 0 | 10/10 | - | 8.1 | 18.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 294.6 | 22.98 | 0 | 0 / 0 | 10/10 | - | 8.0 | 18.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 310.0 | 23.01 | 0 | 0 / 0 | 10/10 | - | 8.2 | 18.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 288.1 | 23.03 | 0 | 0 / 0 | 10/10 | - | 7.9 | 18.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 284.1 | 23.43 | 0 | 0 / 0 | 10/10 | - | 7.2 | 17.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 268.9 | 22.96 | 0 | 0 / 0 | 10/10 | 360.7 | 8.2 | 18.3 |
| combined | all of the above in one run | **8/10** | 97/100 | 310.1 | 13.48 | 0 | 0 / 0 | 10/10 | 540.9 | 7.3 | 13.0 |

Failed runs: 2
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 2: found (missed ['T9'])
