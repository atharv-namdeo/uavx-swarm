# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 200.0 | 27.59 | 0 | 0 / 0 | 10/10 | - | 8.7 | 22.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 220.9 | 22.85 | 0 | 0 / 0 | 10/10 | - | 8.3 | 20.1 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 237.4 | 27.91 | 0 | 0 / 0 | 10/10 | - | 8.0 | 19.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 222.9 | 22.83 | 0 | 0 / 0 | 10/10 | - | 8.0 | 21.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 207.1 | 22.82 | 0 | 0 / 0 | 10/10 | - | 7.5 | 21.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 217.2 | 22.82 | 0 | 0 / 0 | 10/10 | - | 7.6 | 21.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 210.5 | 22.89 | 0 | 0 / 0 | 10/10 | - | 8.7 | 21.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 197.2 | 26.56 | 0 | 0 / 0 | 10/10 | - | 8.5 | 21.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 209.6 | 25.65 | 0 | 0 / 0 | 10/10 | - | 6.8 | 19.0 |
| combined | all of the above in one run | **9/10** | 99/100 | 246.4 | 23.0 | 0 | 0 / 0 | 10/10 | - | 5.9 | 17.1 |

Failed runs: 1
- combined seed 41: found (missed ['T8'])
