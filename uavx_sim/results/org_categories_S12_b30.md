# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 189.9 | 26.68 | 0 | 0 / 0 | 10/10 | - | 5.8 | 15.9 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 224.1 | 23.72 | 0 | 0 / 0 | 10/10 | - | 5.3 | 14.2 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 231.8 | 27.98 | 0 | 0 / 0 | 10/10 | - | 5.4 | 14.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 218.1 | 24.84 | 0 | 0 / 0 | 10/10 | - | 5.6 | 15.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 186.4 | 25.07 | 0 | 0 / 0 | 10/10 | - | 5.8 | 15.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 195.3 | 24.3 | 0 | 0 / 0 | 10/10 | - | 5.7 | 15.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 202.1 | 29.01 | 0 | 0 / 0 | 10/10 | - | 5.7 | 15.4 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 189.7 | 22.83 | 0 | 0 / 0 | 10/10 | - | 5.9 | 15.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 191.4 | 26.68 | 0 | 0 / 0 | 10/10 | - | 5.5 | 16.3 |
| combined | all of the above in one run | **10/10** | 100/100 | 240.6 | 22.79 | 0 | 0 / 0 | 10/10 | - | 5.1 | 12.5 |

Failed runs: 0
