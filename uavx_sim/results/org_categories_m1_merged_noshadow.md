# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 219.9 | 22.92 | 0 | 0 / 0 | 20/20 | - | 6.1 | 20.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 270.6 | 24.07 | 0 | 0 / 0 | 20/20 | - | 6.1 | 20.0 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 281.9 | 24.07 | 0 | 0 / 0 | 20/20 | - | 5.9 | 19.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 265.0 | 24.07 | 0 | 0 / 0 | 20/20 | - | 6.1 | 19.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 221.0 | 22.92 | 0 | 0 / 0 | 20/20 | - | 6.1 | 20.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 225.4 | 22.92 | 0 | 0 / 0 | 20/20 | - | 6.2 | 20.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 230.3 | 24.07 | 0 | 0 / 0 | 20/20 | - | 6.2 | 19.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 221.8 | 22.94 | 0 | 0 / 0 | 20/20 | - | 6.2 | 20.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 221.4 | 23.27 | 0 | 0 / 0 | 20/20 | - | 5.6 | 19.9 |
| combined | all of the above in one run | **14/20** | 192/200 | 313.8 | 23.25 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.9 |

Failed runs: 7
- double_failure seed 15: found (missed ['T10'])
- combined seed 6: found (missed ['T4', 'T8'])
- combined seed 7: found (missed ['T9'])
- combined seed 8: found (missed ['T8'])
- combined seed 9: found (missed ['T2', 'T9'])
- combined seed 15: found (missed ['T10'])
- combined seed 16: found (missed ['T7'])
