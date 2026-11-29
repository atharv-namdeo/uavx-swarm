# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 211.9 | 25.11 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 249.0 | 23.33 | 0 | 0 / 0 | 20/20 | - | 7.3 | 18.7 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 276.5 | 22.9 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 243.9 | 23.33 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 212.5 | 25.2 | 0 | 0 / 0 | 20/20 | - | 7.8 | 20.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 216.8 | 22.09 | 0 | 0 / 0 | 20/20 | - | 8.1 | 20.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 218.1 | 22.09 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 210.0 | 25.21 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 209.9 | 23.01 | 0 | 0 / 0 | 20/20 | - | 6.8 | 20.0 |
| combined | all of the above in one run | **17/20** | 197/200 | 295.8 | 23.23 | 0 | 0 / 0 | 20/20 | - | 8.0 | 17.3 |

Failed runs: 4
- double_failure seed 96: found (missed ['T10'])
- combined seed 92: found (missed ['T10'])
- combined seed 93: found (missed ['T10'])
- combined seed 98: found (missed ['T6'])
