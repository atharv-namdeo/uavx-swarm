# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **19/20** | 199/200 | 276.8 | 23.39 | 0 | 0 / 0 | 20/20 | - | 7.8 | 20.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 309.6 | 23.03 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.7 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 333.5 | 11.64 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **19/20** | 199/200 | 294.2 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **19/20** | 199/200 | 284.6 | 23.39 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 285.2 | 22.95 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 302.6 | 22.95 | 0 | 0 / 0 | 20/20 | - | 8.2 | 21.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **19/20** | 199/200 | 278.2 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **19/20** | 199/200 | 277.2 | 22.99 | 0 | 0 / 0 | 20/20 | - | 7.4 | 20.1 |
| combined | all of the above in one run | **14/20** | 192/200 | 325.1 | 17.03 | 0 | 0 / 0 | 20/20 | - | 7.6 | 16.3 |

Failed runs: 13
- baseline seed 15: found (missed ['T9'])
- uav_failure seed 15: found (missed ['T7'])
- double_failure seed 11: found (missed ['T8'])
- failsafe_failure seed 15: found (missed ['T7'])
- uav_radio_outage seed 15: found (missed ['T7'])
- packet_loss seed 15: found (missed ['T9'])
- battery_fault seed 0: found (missed ['T8'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 5: found (missed ['T10'])
- combined seed 9: found (missed ['T8'])
- combined seed 12: found (missed ['T7', 'T8'])
- combined seed 15: found (missed ['T7'])
- combined seed 16: found (missed ['T6'])
