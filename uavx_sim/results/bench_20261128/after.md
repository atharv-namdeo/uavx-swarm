# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 267.8 | 26.04 | 0 | 0 / 0 | 10/10 | - | 8.0 | 19.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 307.7 | 24.15 | 0 | 0 / 0 | 10/10 | - | 7.7 | 16.7 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 298.4 | 11.64 | 0 | 0 / 0 | 10/10 | - | 7.2 | 14.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 294.7 | 24.15 | 0 | 0 / 0 | 10/10 | - | 7.9 | 16.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 287.8 | 23.14 | 0 | 0 / 0 | 10/10 | - | 7.7 | 18.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 291.5 | 22.94 | 0 | 0 / 0 | 10/10 | - | 7.9 | 19.5 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 305.4 | 22.94 | 0 | 0 / 0 | 10/10 | - | 8.1 | 19.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 274.4 | 27.57 | 0 | 0 / 0 | 10/10 | - | 8.0 | 18.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 280.0 | 25.32 | 0 | 0 / 0 | 10/10 | - | 7.6 | 18.8 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 274.9 | 22.8 | 0 | 0 / 0 | 10/10 | 314.7 | 8.2 | 19.1 |
| combined | all of the above in one run | **10/10** | 100/100 | 312.1 | 16.17 | 0 | 0 / 0 | 10/10 | 493.3 | 7.4 | 13.4 |

Failed runs: 0
