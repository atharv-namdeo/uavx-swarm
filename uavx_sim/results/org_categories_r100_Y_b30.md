# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 181.8 | 27.72 | 0 | 0 / 0 | 10/10 | - | 8.2 | 17.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 216.9 | 26.83 | 0 | 0 / 0 | 10/10 | - | 7.7 | 15.6 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 248.8 | 26.83 | 0 | 0 / 0 | 10/10 | - | 7.1 | 14.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 242.9 | 27.07 | 0 | 0 / 0 | 10/10 | - | 7.8 | 15.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 181.0 | 27.72 | 0 | 0 / 0 | 10/10 | - | 8.1 | 17.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 188.1 | 29.54 | 0 | 0 / 0 | 10/10 | - | 8.8 | 18.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 194.7 | 29.14 | 0 | 0 / 0 | 10/10 | - | 8.8 | 18.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 185.6 | 23.96 | 0 | 0 / 0 | 10/10 | - | 8.1 | 17.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 189.4 | 25.93 | 0 | 0 / 0 | 10/10 | - | 7.9 | 18.1 |
| combined | all of the above in one run | **10/10** | 100/100 | 244.0 | 27.56 | 0 | 0 / 0 | 10/10 | - | 6.7 | 13.4 |

Failed runs: 0
