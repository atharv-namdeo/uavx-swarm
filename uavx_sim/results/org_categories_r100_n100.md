# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 189.7 | 23.29 | 0 | 0 / 0 | 20/20 | - | 9.7 | 21.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 201.6 | 27.84 | 0 | 0 / 0 | 20/20 | - | 9.8 | 20.4 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 217.5 | 25.95 | 0 | 0 / 0 | 20/20 | - | 9.4 | 19.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 198.5 | 27.26 | 0 | 0 / 0 | 20/20 | - | 9.6 | 20.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 190.5 | 23.28 | 0 | 0 / 0 | 20/20 | - | 9.7 | 21.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 196.8 | 23.42 | 0 | 0 / 0 | 20/20 | - | 10.8 | 22.5 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 202.9 | 27.09 | 0 | 0 / 0 | 20/20 | - | 10.7 | 22.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 188.5 | 23.02 | 0 | 0 / 0 | 20/20 | - | 9.5 | 20.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 190.1 | 23.47 | 0 | 0 / 0 | 20/20 | - | 9.5 | 22.2 |
| combined | all of the above in one run | **18/20** | 198/200 | 247.2 | 23.27 | 0 | 0 / 0 | 20/20 | - | 10.3 | 18.3 |

Failed runs: 2
- combined seed 8: found (missed ['T8'])
- combined seed 10: found (missed ['T10'])
