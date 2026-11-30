# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 182.7 | 23.68 | 0 | 0 / 0 | 20/20 | - | 9.9 | 21.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 204.3 | 22.01 | 0 | 0 / 0 | 20/20 | - | 9.8 | 20.9 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 220.9 | 22.98 | 0 | 0 / 0 | 20/20 | - | 9.6 | 19.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **19/20** | 198/200 | 195.9 | 22.01 | 0 | 0 / 0 | 20/20 | - | 9.5 | 20.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 183.0 | 24.28 | 0 | 0 / 0 | 20/20 | - | 9.9 | 21.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 182.1 | 25.57 | 0 | 0 / 0 | 20/20 | - | 11.1 | 22.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 187.8 | 26.74 | 0 | 0 / 0 | 20/20 | - | 11.3 | 22.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 182.0 | 23.18 | 0 | 0 / 0 | 20/20 | - | 10.0 | 21.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 182.0 | 23.48 | 0 | 0 / 0 | 20/20 | - | 9.3 | 21.9 |
| combined | all of the above in one run | **19/20** | 199/200 | 234.1 | 22.76 | 0 | 0 / 0 | 20/20 | - | 10.1 | 18.2 |

Failed runs: 2
- failsafe_failure seed 33: found (missed ['T10', 'T7'])
- combined seed 29: found (missed ['T10'])
