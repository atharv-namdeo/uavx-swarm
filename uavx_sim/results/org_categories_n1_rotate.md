# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 233.9 | 22.89 | 0 | 0 / 0 | 20/20 | - | 5.8 | 17.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 258.3 | 23.0 | 0 | 0 / 0 | 20/20 | - | 5.7 | 17.4 |
| double_failure | two hard failures, 400 s and 700 s | **17/20** | 197/200 | 318.5 | 17.05 | 0 | 0 / 0 | 20/20 | - | 5.5 | 17.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 252.0 | 22.96 | 0 | 0 / 0 | 20/20 | - | 5.7 | 17.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 234.2 | 22.91 | 0 | 0 / 0 | 20/20 | - | 5.8 | 17.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 241.4 | 22.93 | 0 | 0 / 0 | 20/20 | - | 5.8 | 17.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 239.9 | 22.93 | 0 | 0 / 0 | 20/20 | - | 5.9 | 17.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 235.8 | 22.72 | 0 | 0 / 0 | 20/20 | - | 5.8 | 17.4 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 235.0 | 22.98 | 0 | 0 / 0 | 20/20 | - | 6.3 | 18.5 |
| combined | all of the above in one run | **15/20** | 194/200 | 293.1 | 23.05 | 0 | 0 / 0 | 20/20 | - | 6.6 | 17.5 |

Failed runs: 9
- uav_failure seed 15: found (missed ['T10'])
- double_failure seed 8: found (missed ['T8'])
- double_failure seed 15: found (missed ['T10'])
- double_failure seed 16: found (missed ['T8'])
- combined seed 3: found (missed ['T9'])
- combined seed 11: found (missed ['T10'])
- combined seed 14: found (missed ['T7'])
- combined seed 15: found (missed ['T7'])
- combined seed 19: found (missed ['T10', 'T2'])
