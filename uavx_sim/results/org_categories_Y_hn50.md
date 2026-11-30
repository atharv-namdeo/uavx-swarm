# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 189.2 | 22.86 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 212.9 | 25.51 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.1 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 226.9 | 22.98 | 0 | 0 / 0 | 20/20 | - | 7.4 | 18.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 203.3 | 22.0 | 0 | 0 / 0 | 20/20 | - | 7.4 | 19.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 189.9 | 22.51 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 190.3 | 22.33 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 197.2 | 22.8 | 0 | 0 / 0 | 20/20 | - | 8.6 | 21.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 187.7 | 22.49 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 188.4 | 22.98 | 0 | 0 / 0 | 20/20 | - | 6.5 | 20.0 |
| combined | all of the above in one run | **16/20** | 195/200 | 232.5 | 22.91 | 0 | 0 / 0 | 20/20 | - | 7.5 | 17.1 |

Failed runs: 5
- uav_failure seed 20: found (missed ['T10'])
- combined seed 29: found (missed ['T10'])
- combined seed 33: found (missed ['T10', 'T8'])
- combined seed 34: found (missed ['T9'])
- combined seed 38: found (missed ['T4'])
