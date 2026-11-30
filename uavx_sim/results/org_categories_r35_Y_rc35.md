# Organiser test categories (R_COMM 35 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 199.9 | 22.6 | 0 | 0 / 0 | 10/10 | - | 7.3 | 21.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 220.0 | 25.42 | 0 | 0 / 0 | 10/10 | - | 6.9 | 18.9 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 229.2 | 22.91 | 0 | 0 / 0 | 10/10 | - | 6.3 | 17.4 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 228.0 | 22.6 | 0 | 0 / 0 | 10/10 | - | 6.7 | 18.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 190.3 | 22.7 | 0 | 0 / 0 | 10/10 | - | 6.1 | 19.0 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 196.7 | 22.59 | 0 | 0 / 0 | 10/10 | - | 6.3 | 19.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 211.4 | 22.7 | 0 | 0 / 0 | 10/10 | - | 7.0 | 20.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 204.4 | 22.6 | 0 | 0 / 0 | 10/10 | - | 7.2 | 20.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 194.0 | 22.83 | 0 | 0 / 0 | 10/10 | - | 6.2 | 20.2 |
| combined | all of the above in one run | **10/10** | 100/100 | 309.5 | 22.97 | 0 | 0 / 0 | 10/10 | - | 6.3 | 16.8 |

Failed runs: 0
