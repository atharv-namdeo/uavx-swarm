# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 224.7 | 22.97 | 0 | 0 / 0 | 20/20 | - | 6.0 | 18.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 251.6 | 22.89 | 0 | 0 / 0 | 20/20 | - | 6.3 | 16.7 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 276.5 | 23.11 | 0 | 0 / 0 | 20/20 | - | 5.9 | 15.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 244.4 | 22.89 | 0 | 0 / 0 | 20/20 | - | 6.3 | 16.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 225.6 | 22.95 | 0 | 0 / 0 | 20/20 | - | 6.1 | 18.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 230.1 | 22.97 | 0 | 0 / 0 | 20/20 | - | 6.1 | 18.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 235.4 | 23.08 | 0 | 0 / 0 | 20/20 | - | 6.1 | 17.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 221.9 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.1 | 18.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 219.1 | 23.0 | 0 | 0 / 0 | 20/20 | - | 5.5 | 17.6 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 226.0 | 22.92 | 0 | 0 / 0 | 20/20 | 159.0 | 6.4 | 17.4 |
| combined | all of the above in one run | **19/20** | 199/200 | 302.2 | 23.21 | 0 | 0 / 0 | 20/20 | 436.2 | 7.9 | 16.0 |

Failed runs: 2
- double_failure seed 16: found (missed ['T9'])
- combined seed 18: found (missed ['T10'])
