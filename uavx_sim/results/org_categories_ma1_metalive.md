# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 219.1 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 246.6 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.4 | 19.0 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 198/200 | 266.1 | 23.05 | 0 | 0 / 0 | 20/20 | - | 7.4 | 18.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 252.3 | 23.44 | 0 | 0 / 0 | 20/20 | - | 7.4 | 19.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 219.7 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 241.3 | 23.44 | 0 | 0 / 0 | 20/20 | - | 8.2 | 20.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 250.5 | 25.21 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 229.2 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.4 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 231.0 | 22.95 | 0 | 0 / 0 | 20/20 | - | 6.9 | 20.1 |
| combined | all of the above in one run | **16/20** | 192/200 | 285.9 | 23.22 | 0 | 0 / 0 | 20/20 | - | 7.8 | 17.9 |

Failed runs: 5
- double_failure seed 11: found (missed ['T6', 'T8'])
- combined seed 9: found (missed ['T10', 'T2'])
- combined seed 12: found (missed ['T7', 'T8', 'T9'])
- combined seed 15: found (missed ['T7', 'T9'])
- combined seed 19: found (missed ['T10'])
