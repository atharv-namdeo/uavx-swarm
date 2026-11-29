# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 225.2 | 27.94 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 256.0 | 24.18 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.1 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 197/200 | 280.1 | 23.44 | 0 | 0 / 0 | 20/20 | - | 7.5 | 18.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 259.0 | 17.6 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 226.5 | 25.37 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.0 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 234.0 | 22.89 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 242.7 | 23.11 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 225.4 | 22.91 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.7 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 230.2 | 23.61 | 0 | 0 / 0 | 20/20 | - | 6.9 | 20.0 |
| combined | all of the above in one run | **15/20** | 193/200 | 278.5 | 22.79 | 0 | 0 / 0 | 20/20 | - | 7.5 | 17.6 |

Failed runs: 6
- double_failure seed 11: found (missed ['T6', 'T7', 'T8'])
- combined seed 1: found (missed ['T8'])
- combined seed 9: found (missed ['T10', 'T8'])
- combined seed 12: found (missed ['T7', 'T9'])
- combined seed 18: found (missed ['T10'])
- combined seed 19: found (missed ['T10'])
