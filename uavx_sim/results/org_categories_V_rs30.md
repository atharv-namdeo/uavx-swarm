# Organiser test categories (R_COMM 50 m, R_SAFE 30 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 195.2 | 32.92 | 0 | 0 / 0 | 10/10 | - | 7.6 | 21.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 212.8 | 33.24 | 0 | 0 / 0 | 10/10 | - | 7.9 | 19.6 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 221.2 | 33.24 | 0 | 0 / 0 | 10/10 | - | 7.4 | 18.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 222.2 | 33.28 | 0 | 0 / 0 | 10/10 | - | 7.5 | 20.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 198.0 | 33.01 | 0 | 0 / 0 | 10/10 | - | 6.8 | 20.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 205.1 | 33.12 | 0 | 0 / 0 | 10/10 | - | 6.9 | 20.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 210.3 | 33.16 | 0 | 0 / 0 | 10/10 | - | 8.1 | 21.4 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 195.7 | 32.9 | 0 | 0 / 0 | 10/10 | - | 7.7 | 20.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 191.6 | 33.02 | 0 | 0 / 0 | 10/10 | - | 6.6 | 20.5 |
| combined | all of the above in one run | **10/10** | 100/100 | 274.0 | 32.73 | 0 | 0 / 0 | 10/10 | - | 7.5 | 17.2 |

Failed runs: 0
