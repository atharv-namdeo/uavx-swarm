# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 176.4 | 23.43 | 0 | 0 / 0 | 10/10 | - | 9.8 | 21.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 207.1 | 26.47 | 0 | 0 / 0 | 10/10 | - | 9.9 | 20.5 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 212.4 | 26.53 | 0 | 0 / 0 | 10/10 | - | 9.4 | 19.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 214.1 | 23.41 | 0 | 0 / 0 | 10/10 | - | 9.5 | 20.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 178.0 | 23.43 | 0 | 0 / 0 | 10/10 | - | 9.7 | 21.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 185.3 | 27.54 | 0 | 0 / 0 | 10/10 | - | 11.2 | 22.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 197.4 | 26.94 | 0 | 0 / 0 | 10/10 | - | 11.3 | 22.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 179.4 | 23.37 | 0 | 0 / 0 | 10/10 | - | 9.9 | 20.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 183.3 | 25.54 | 0 | 0 / 0 | 10/10 | - | 9.0 | 21.9 |
| combined | all of the above in one run | **10/10** | 100/100 | 266.8 | 27.43 | 0 | 0 / 0 | 10/10 | - | 10.2 | 18.6 |

Failed runs: 0
