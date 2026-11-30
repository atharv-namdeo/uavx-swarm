# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 194.3 | 22.82 | 0 | 0 / 0 | 10/10 | - | 9.8 | 22.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 218.8 | 29.54 | 0 | 0 / 0 | 10/10 | - | 9.9 | 21.3 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 232.3 | 29.54 | 0 | 0 / 0 | 10/10 | - | 9.5 | 20.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 219.3 | 23.76 | 0 | 0 / 0 | 10/10 | - | 9.2 | 22.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 192.5 | 22.87 | 0 | 0 / 0 | 10/10 | - | 9.7 | 22.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 202.8 | 22.93 | 0 | 0 / 0 | 10/10 | - | 10.7 | 23.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 205.4 | 25.37 | 0 | 0 / 0 | 10/10 | - | 11.4 | 22.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 202.8 | 23.03 | 0 | 0 / 0 | 10/10 | - | 9.9 | 22.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 204.9 | 23.66 | 0 | 0 / 0 | 10/10 | - | 9.6 | 22.5 |
| combined | all of the above in one run | **9/10** | 99/100 | 225.4 | 25.86 | 0 | 0 / 0 | 10/10 | - | 8.0 | 18.0 |

Failed runs: 1
- combined seed 43: found (missed ['T9'])
