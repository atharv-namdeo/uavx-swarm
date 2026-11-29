# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 234.4 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 260.2 | 24.12 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.7 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 267.1 | 23.12 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 249.5 | 23.25 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 231.5 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 241.1 | 23.2 | 0 | 0 / 0 | 20/20 | - | 8.3 | 20.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 246.7 | 23.57 | 0 | 0 / 0 | 20/20 | - | 7.8 | 20.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 232.5 | 22.92 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 232.2 | 22.98 | 0 | 0 / 0 | 20/20 | - | 6.6 | 19.3 |
| combined | all of the above in one run | **17/20** | 196/200 | 298.0 | 23.53 | 0 | 0 / 0 | 20/20 | - | 8.1 | 17.9 |

Failed runs: 4
- double_failure seed 16: found (missed ['T8'])
- combined seed 12: found (missed ['T7', 'T9'])
- combined seed 15: found (missed ['T7'])
- combined seed 19: found (missed ['T10'])
