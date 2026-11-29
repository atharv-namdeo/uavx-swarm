# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 231.9 | 23.97 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 267.5 | 23.37 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.8 |
| double_failure | two hard failures, 400 s and 700 s | **18/20** | 198/200 | 281.8 | 23.37 | 0 | 0 / 0 | 20/20 | - | 7.1 | 17.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 263.0 | 24.69 | 0 | 0 / 0 | 20/20 | - | 7.4 | 19.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 240.5 | 23.23 | 0 | 0 / 0 | 20/20 | - | 7.8 | 20.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 237.8 | 22.95 | 0 | 0 / 0 | 20/20 | - | 8.3 | 20.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 249.3 | 24.43 | 0 | 0 / 0 | 20/20 | - | 8.2 | 20.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 236.3 | 23.45 | 0 | 0 / 0 | 20/20 | - | 7.2 | 19.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 233.1 | 23.03 | 0 | 0 / 0 | 20/20 | - | 6.9 | 20.2 |
| combined | all of the above in one run | **15/20** | 193/200 | 294.4 | 22.94 | 0 | 0 / 0 | 20/20 | - | 7.6 | 17.7 |

Failed runs: 7
- double_failure seed 11: found (missed ['T8'])
- double_failure seed 12: found (missed ['T7'])
- combined seed 1: found (missed ['T8'])
- combined seed 4: found (missed ['T8'])
- combined seed 9: found (missed ['T10', 'T8'])
- combined seed 12: found (missed ['T7', 'T8'])
- combined seed 19: found (missed ['T10'])
