# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 193.9 | 22.81 | 0 | 0 / 0 | 10/10 | - | 8.1 | 21.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 219.8 | 22.83 | 0 | 0 / 0 | 10/10 | - | 7.8 | 19.1 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 237.5 | 22.83 | 0 | 0 / 0 | 10/10 | - | 7.2 | 17.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 221.6 | 22.77 | 0 | 0 / 0 | 10/10 | - | 7.7 | 19.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 187.1 | 22.81 | 0 | 0 / 0 | 10/10 | - | 7.0 | 19.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 193.1 | 23.11 | 0 | 0 / 0 | 10/10 | - | 7.4 | 20.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 207.2 | 22.78 | 0 | 0 / 0 | 10/10 | - | 8.3 | 21.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 195.6 | 25.09 | 0 | 0 / 0 | 10/10 | - | 8.1 | 20.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 190.9 | 23.67 | 0 | 0 / 0 | 10/10 | - | 6.9 | 20.5 |
| combined | all of the above in one run | **9/10** | 99/100 | 275.9 | 22.79 | 0 | 0 / 0 | 10/10 | - | 7.5 | 17.0 |

Failed runs: 1
- combined seed 46: found (missed ['T7'])
