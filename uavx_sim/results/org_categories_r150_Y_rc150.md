# Organiser test categories (R_COMM 150 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 177.8 | 23.29 | 0 | 0 / 0 | 10/10 | - | 14.8 | 24.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 197.2 | 24.5 | 0 | 0 / 0 | 10/10 | - | 13.8 | 22.6 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 219.2 | 30.5 | 0 | 0 / 0 | 10/10 | - | 12.7 | 21.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 198.2 | 25.93 | 0 | 0 / 0 | 10/10 | - | 13.8 | 22.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 179.1 | 23.29 | 0 | 0 / 0 | 10/10 | - | 15.0 | 24.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 189.6 | 23.47 | 0 | 0 / 0 | 10/10 | - | 15.6 | 24.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 190.7 | 30.48 | 0 | 0 / 0 | 10/10 | - | 17.6 | 26.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 178.2 | 23.21 | 0 | 0 / 0 | 10/10 | - | 14.8 | 23.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 177.9 | 23.99 | 0 | 0 / 0 | 10/10 | - | 13.6 | 24.8 |
| combined | all of the above in one run | **9/10** | 99/100 | 242.3 | 30.17 | 0 | 0 / 0 | 10/10 | - | 14.5 | 20.4 |

Failed runs: 1
- combined seed 44: found (missed ['T4'])
