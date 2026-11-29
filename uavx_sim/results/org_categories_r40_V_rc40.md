# Organiser test categories (R_COMM 40 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 192.6 | 22.9 | 0 | 0 / 0 | 10/10 | - | 7.0 | 20.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 220.2 | 22.83 | 0 | 0 / 0 | 10/10 | - | 7.3 | 18.9 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 236.8 | 27.83 | 0 | 0 / 0 | 10/10 | - | 6.6 | 17.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 217.8 | 22.96 | 0 | 0 / 0 | 10/10 | - | 6.8 | 18.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 187.0 | 22.9 | 0 | 0 / 0 | 10/10 | - | 6.3 | 19.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 196.9 | 22.83 | 0 | 0 / 0 | 10/10 | - | 6.9 | 19.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 205.2 | 22.58 | 0 | 0 / 0 | 10/10 | - | 7.9 | 21.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 193.0 | 22.79 | 0 | 0 / 0 | 10/10 | - | 7.2 | 19.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 192.2 | 22.84 | 0 | 0 / 0 | 10/10 | - | 5.7 | 19.5 |
| combined | all of the above in one run | **9/10** | 99/100 | 280.2 | 22.83 | 0 | 0 / 0 | 10/10 | - | 7.1 | 17.3 |

Failed runs: 1
- combined seed 44: found (missed ['T4'])
