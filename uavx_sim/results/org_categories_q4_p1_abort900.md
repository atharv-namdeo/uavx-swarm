# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 224.2 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.6 | 13.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 234.7 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.5 | 13.4 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 267.7 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.4 | 13.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 237.8 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.6 | 13.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 226.3 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.6 | 13.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 242.0 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.7 | 13.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 246.7 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.8 | 13.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 224.2 | 22.5 | 0 | 0 / 0 | 20/20 | - | 5.6 | 13.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 226.2 | 22.5 | 0 | 0 / 0 | 20/20 | - | 6.0 | 14.6 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 232.1 | 22.5 | 0 | 0 / 0 | 20/20 | 231.6 | 6.0 | 14.2 |
| combined | all of the above in one run | **18/20** | 200/200 | 287.4 | 22.5 | 0 | 0 / 0 | 20/20 | 357.3 | 6.8 | 13.9 |

Failed runs: 3
- double_failure seed 15: found (missed ['T10'])
- combined seed 11: priority
- combined seed 16: priority
