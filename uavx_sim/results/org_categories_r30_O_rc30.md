# Organiser test categories (R_COMM 30 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 256.0 | 23.07 | 0 | 0 / 0 | 10/10 | - | 6.4 | 24.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 284.1 | 22.91 | 0 | 0 / 0 | 10/10 | - | 6.0 | 19.8 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 292.8 | 26.43 | 0 | 0 / 0 | 10/10 | - | 5.6 | 17.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 270.3 | 22.91 | 0 | 0 / 0 | 10/10 | - | 6.0 | 19.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 256.0 | 23.07 | 0 | 0 / 0 | 10/10 | - | 6.4 | 24.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 259.9 | 22.3 | 0 | 0 / 0 | 10/10 | - | 6.4 | 24.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 266.4 | 22.3 | 0 | 0 / 0 | 10/10 | - | 6.4 | 24.7 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 254.5 | 23.24 | 0 | 0 / 0 | 10/10 | - | 6.2 | 23.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 241.8 | 23.04 | 0 | 0 / 0 | 10/10 | - | 4.9 | 19.0 |
| combined | all of the above in one run | **7/10** | 97/100 | 324.4 | 22.3 | 0 | 0 / 0 | 10/10 | - | 5.6 | 16.9 |

Failed runs: 3
- combined seed 40: found (missed ['T10'])
- combined seed 42: found (missed ['T9'])
- combined seed 44: found (missed ['T1'])
