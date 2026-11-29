# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 231.5 | 26.84 | 0 | 0 / 0 | 10/10 | - | 7.1 | 20.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 264.2 | 27.89 | 0 | 0 / 0 | 10/10 | - | 7.4 | 20.0 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 288.1 | 23.09 | 0 | 0 / 0 | 10/10 | - | 7.7 | 19.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 251.6 | 25.43 | 0 | 0 / 0 | 10/10 | - | 6.9 | 19.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 231.5 | 26.84 | 0 | 0 / 0 | 10/10 | - | 7.1 | 20.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 246.8 | 26.79 | 0 | 0 / 0 | 10/10 | - | 8.2 | 21.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 252.9 | 23.85 | 0 | 0 / 0 | 10/10 | - | 8.2 | 20.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 237.0 | 22.91 | 0 | 0 / 0 | 10/10 | - | 7.1 | 19.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 246.8 | 27.75 | 0 | 0 / 0 | 10/10 | - | 6.8 | 20.4 |
| combined | all of the above in one run | **9/10** | 99/100 | 286.6 | 26.03 | 0 | 0 / 0 | 10/10 | - | 5.8 | 16.3 |

Failed runs: 1
- combined seed 49: found (missed ['T8'])
