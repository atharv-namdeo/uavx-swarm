# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **19/20** | 199/200 | 212.7 | 23.44 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 243.0 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.7 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 278.7 | 23.4 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 235.0 | 25.33 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **19/20** | 199/200 | 212.6 | 23.44 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 218.9 | 23.39 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 226.7 | 23.39 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 213.6 | 23.42 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 217.9 | 23.19 | 0 | 0 / 0 | 20/20 | - | 6.8 | 20.0 |
| combined | all of the above in one run | **17/20** | 197/200 | 270.9 | 22.87 | 0 | 0 / 0 | 20/20 | - | 8.0 | 17.4 |

Failed runs: 6
- baseline seed 92: found (missed ['T10'])
- double_failure seed 96: found (missed ['T10'])
- uav_radio_outage seed 92: found (missed ['T10'])
- combined seed 92: found (missed ['T10'])
- combined seed 97: found (missed ['T10'])
- combined seed 98: found (missed ['T6'])
