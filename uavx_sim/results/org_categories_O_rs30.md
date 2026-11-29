# Organiser test categories (R_COMM 50 m, R_SAFE 30 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 245.8 | 33.07 | 0 | 0 / 0 | 10/10 | - | 6.9 | 19.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 266.3 | 32.97 | 0 | 0 / 0 | 10/10 | - | 7.1 | 19.4 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 286.3 | 32.97 | 0 | 0 / 0 | 10/10 | - | 7.1 | 19.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 272.9 | 33.05 | 0 | 0 / 0 | 10/10 | - | 6.8 | 19.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 230.9 | 33.23 | 0 | 0 / 0 | 10/10 | - | 7.4 | 20.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 241.7 | 32.93 | 0 | 0 / 0 | 10/10 | - | 7.6 | 20.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 252.0 | 33.87 | 0 | 0 / 0 | 10/10 | - | 7.1 | 19.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 237.7 | 33.01 | 0 | 0 / 0 | 10/10 | - | 7.1 | 19.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 242.4 | 34.24 | 0 | 0 / 0 | 10/10 | - | 7.0 | 20.8 |
| combined | all of the above in one run | **8/10** | 98/100 | 315.4 | 33.06 | 0 | 0 / 0 | 10/10 | - | 7.5 | 18.2 |

Failed runs: 3
- failsafe_failure seed 45: found (missed ['T10'])
- combined seed 43: found (missed ['T9'])
- combined seed 46: found (missed ['T7'])
