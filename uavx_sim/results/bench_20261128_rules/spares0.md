# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 266.7 | 24.88 | 0 | 0 / 0 | 10/10 | - | 8.2 | 16.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 352.1 | 22.99 | 0 | 0 / 0 | 10/10 | - | 7.9 | 16.1 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 358.0 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.6 | 15.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 328.8 | 24.75 | 0 | 0 / 0 | 10/10 | - | 7.9 | 16.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 261.9 | 22.97 | 0 | 0 / 0 | 10/10 | - | 8.2 | 16.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 296.0 | 24.92 | 0 | 0 / 0 | 10/10 | - | 8.2 | 16.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 303.4 | 30.6 | 0 | 0 / 0 | 10/10 | - | 8.2 | 16.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 285.0 | 24.5 | 0 | 0 / 0 | 10/10 | - | 8.2 | 16.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 272.0 | 22.93 | 0 | 0 / 0 | 10/10 | - | 7.4 | 16.5 |
| combined | all of the above in one run | **9/10** | 99/100 | 389.2 | 18.73 | 0 | 0 / 0 | 10/10 | - | 7.4 | 14.7 |

Failed runs: 2
- double_failure seed 0: found (missed ['T8'])
- combined seed 5: found (missed ['T10'])
