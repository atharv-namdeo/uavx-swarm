# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 279.4 | 23.02 | 0 | 0 / 0 | 10/10 | - | 8.6 | 19.9 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 285.4 | 23.38 | 0 | 0 / 0 | 10/10 | - | 7.9 | 16.7 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 296.9 | 23.12 | 0 | 0 / 0 | 10/10 | - | 7.5 | 14.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 286.2 | 23.4 | 0 | 0 / 0 | 10/10 | - | 7.8 | 16.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 280.0 | 23.04 | 0 | 0 / 0 | 10/10 | - | 8.4 | 19.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 281.2 | 22.99 | 0 | 0 / 0 | 10/10 | - | 8.3 | 19.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 307.1 | 22.92 | 0 | 0 / 0 | 10/10 | - | 8.3 | 18.7 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 277.8 | 22.97 | 0 | 0 / 0 | 10/10 | - | 8.4 | 19.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 281.7 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.8 | 18.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 290.7 | 22.99 | 0 | 0 / 0 | 10/10 | 299.3 | 8.7 | 19.6 |
| combined | all of the above in one run | **10/10** | 100/100 | 317.6 | 22.7 | 0 | 0 / 0 | 10/10 | 494.9 | 7.2 | 13.3 |

Failed runs: 0
