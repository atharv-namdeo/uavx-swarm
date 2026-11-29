# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 198.5 | 22.78 | 0 | 0 / 0 | 20/20 | - | 7.7 | 20.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 214.2 | 22.84 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.2 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 231.4 | 22.88 | 0 | 0 / 0 | 20/20 | - | 7.4 | 18.4 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 219.3 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 205.8 | 22.82 | 0 | 0 / 0 | 20/20 | - | 6.7 | 19.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 209.3 | 22.9 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 208.2 | 22.84 | 0 | 0 / 0 | 20/20 | - | 8.1 | 21.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 200.0 | 22.84 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 198.3 | 22.78 | 0 | 0 / 0 | 20/20 | - | 6.5 | 20.0 |
| combined | all of the above in one run | **17/20** | 197/200 | 232.6 | 22.78 | 0 | 0 / 0 | 20/20 | - | 7.7 | 17.2 |

Failed runs: 3
- combined seed 6: found (missed ['T8'])
- combined seed 12: found (missed ['T7'])
- combined seed 19: found (missed ['T10'])
