# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 167.6 | 22.67 | 0 | 0 / 0 | 20/20 | - | 7.7 | 21.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 185.6 | 23.07 | 0 | 0 / 0 | 20/20 | - | 7.4 | 19.0 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 193.9 | 22.68 | 0 | 0 / 0 | 20/20 | - | 6.9 | 18.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 180.5 | 22.67 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 166.4 | 22.67 | 0 | 0 / 0 | 20/20 | - | 6.7 | 20.1 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 171.0 | 22.67 | 0 | 0 / 0 | 20/20 | - | 6.8 | 20.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 182.2 | 22.67 | 0 | 0 / 0 | 20/20 | - | 8.1 | 21.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 166.7 | 22.67 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 168.2 | 22.67 | 0 | 0 / 0 | 20/20 | - | 6.5 | 20.6 |
| combined | all of the above in one run | **20/20** | 200/200 | 217.0 | 22.71 | 0 | 0 / 0 | 20/20 | - | 7.4 | 16.8 |

Failed runs: 0
