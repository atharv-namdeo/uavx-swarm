# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 224.2 | 22.89 | 0 | 0 / 0 | 10/10 | - | 9.9 | 20.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 261.2 | 22.9 | 0 | 0 / 0 | 10/10 | - | 10.3 | 20.8 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 274.0 | 22.9 | 0 | 0 / 0 | 10/10 | - | 9.8 | 20.4 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 241.8 | 22.9 | 0 | 0 / 0 | 10/10 | - | 9.6 | 20.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 220.7 | 22.91 | 0 | 0 / 0 | 10/10 | - | 10.8 | 21.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 224.7 | 22.9 | 0 | 0 / 0 | 10/10 | - | 10.9 | 22.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 233.5 | 22.9 | 0 | 0 / 0 | 10/10 | - | 9.7 | 20.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 222.3 | 22.89 | 0 | 0 / 0 | 10/10 | - | 9.9 | 20.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 213.8 | 26.02 | 0 | 0 / 0 | 10/10 | - | 10.1 | 21.8 |
| combined | all of the above in one run | **10/10** | 100/100 | 298.9 | 24.9 | 0 | 0 / 0 | 10/10 | - | 11.1 | 19.7 |

Failed runs: 0
