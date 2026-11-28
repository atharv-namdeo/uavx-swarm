# Organiser test categories (R_COMM 50 m, R_SAFE 30 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 311.5 | 32.94 | 0 | 0 / 0 | 10/10 | - | 7.7 | 21.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 294.3 | 21.29 | 0 | 0 / 0 | 10/10 | - | 7.6 | 20.6 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 326.2 | 21.29 | 0 | 0 / 0 | 10/10 | - | 7.3 | 19.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 328.6 | 33.12 | 0 | 0 / 0 | 10/10 | - | 7.7 | 20.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 303.4 | 32.92 | 0 | 0 / 0 | 10/10 | - | 8.0 | 21.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 296.3 | 32.89 | 0 | 0 / 0 | 10/10 | - | 8.3 | 23.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 321.4 | 32.77 | 0 | 0 / 0 | 10/10 | - | 8.3 | 22.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 295.9 | 33.0 | 0 | 0 / 0 | 10/10 | - | 7.9 | 21.4 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 314.6 | 32.57 | 0 | 0 / 0 | 10/10 | - | 7.5 | 21.8 |
| combined | all of the above in one run | **7/10** | 97/100 | 324.2 | 17.78 | 0 | 0 / 0 | 10/10 | - | 7.3 | 16.8 |

Failed runs: 4
- uav_failure seed 41: found (missed ['T8'])
- combined seed 43: found (missed ['T10'])
- combined seed 44: found (missed ['T4'])
- combined seed 46: found (missed ['T9'])
