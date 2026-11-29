# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 187.6 | 23.39 | 0 | 0 / 0 | 20/20 | - | 7.7 | 20.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 210.3 | 23.17 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.3 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 227.0 | 24.45 | 0 | 0 / 0 | 20/20 | - | 7.3 | 18.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 206.3 | 22.99 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 184.6 | 23.39 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 187.1 | 23.12 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 194.6 | 23.24 | 0 | 0 / 0 | 20/20 | - | 8.3 | 21.4 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 188.6 | 25.74 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 193.4 | 22.95 | 0 | 0 / 0 | 20/20 | - | 6.7 | 20.5 |
| combined | all of the above in one run | **16/20** | 194/200 | 235.6 | 22.9 | 0 | 0 / 0 | 20/20 | - | 7.4 | 17.2 |

Failed runs: 5
- uav_failure seed 20: found (missed ['T10'])
- combined seed 29: found (missed ['T10'])
- combined seed 33: found (missed ['T10', 'T8'])
- combined seed 34: found (missed ['T10', 'T9'])
- combined seed 37: found (missed ['T9'])
