# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 232.3 | 26.39 | 0 | 0 / 0 | 10/10 | - | 5.9 | 15.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 279.4 | 25.19 | 0 | 0 / 0 | 10/10 | - | 5.6 | 14.4 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 301.9 | 27.73 | 0 | 0 / 0 | 10/10 | - | 5.3 | 13.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 272.1 | 25.19 | 0 | 0 / 0 | 10/10 | - | 5.4 | 14.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 231.3 | 26.39 | 0 | 0 / 0 | 10/10 | - | 5.9 | 15.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 237.1 | 23.12 | 0 | 0 / 0 | 10/10 | - | 5.6 | 14.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 239.6 | 22.97 | 0 | 0 / 0 | 10/10 | - | 5.5 | 14.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 234.3 | 23.01 | 0 | 0 / 0 | 10/10 | - | 5.9 | 15.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 229.6 | 22.98 | 0 | 0 / 0 | 10/10 | - | 5.5 | 16.1 |
| combined | all of the above in one run | **10/10** | 100/100 | 286.3 | 27.83 | 0 | 0 / 0 | 10/10 | - | 4.9 | 12.1 |

Failed runs: 0
