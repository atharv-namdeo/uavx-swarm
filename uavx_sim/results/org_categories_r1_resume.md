# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 221.7 | 26.0 | 0 | 0 / 0 | 20/20 | - | 6.9 | 19.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 257.8 | 24.18 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.5 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 197/200 | 270.6 | 27.52 | 0 | 0 / 0 | 20/20 | - | 7.0 | 17.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 252.5 | 17.6 | 0 | 0 / 0 | 20/20 | - | 7.1 | 18.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 229.4 | 23.28 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 239.1 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 238.8 | 22.95 | 0 | 0 / 0 | 20/20 | - | 8.3 | 20.7 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 223.8 | 22.97 | 0 | 0 / 0 | 20/20 | - | 7.0 | 18.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 227.6 | 23.81 | 0 | 0 / 0 | 20/20 | - | 6.8 | 20.0 |
| combined | all of the above in one run | **16/20** | 194/200 | 278.0 | 20.14 | 0 | 0 / 0 | 20/20 | - | 7.6 | 17.7 |

Failed runs: 5
- double_failure seed 11: found (missed ['T6', 'T7', 'T8'])
- combined seed 9: found (missed ['T10', 'T8'])
- combined seed 12: found (missed ['T7', 'T9'])
- combined seed 15: found (missed ['T5'])
- combined seed 19: found (missed ['T10'])
