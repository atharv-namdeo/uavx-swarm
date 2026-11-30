# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 185.0 | 22.86 | 0 | 0 / 0 | 20/20 | - | 9.9 | 21.9 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 210.7 | 22.8 | 0 | 0 / 0 | 20/20 | - | 9.7 | 21.5 |
| double_failure | two hard failures, 400 s and 700 s | **19/20** | 199/200 | 224.6 | 22.85 | 0 | 0 / 0 | 20/20 | - | 9.4 | 19.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 203.1 | 22.8 | 0 | 0 / 0 | 20/20 | - | 9.6 | 21.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 186.1 | 22.84 | 0 | 0 / 0 | 20/20 | - | 9.9 | 21.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 190.2 | 22.85 | 0 | 0 / 0 | 20/20 | - | 10.8 | 23.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 190.5 | 27.97 | 0 | 0 / 0 | 20/20 | - | 11.0 | 22.7 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 184.1 | 23.5 | 0 | 0 / 0 | 20/20 | - | 9.9 | 21.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 191.9 | 26.91 | 0 | 0 / 0 | 20/20 | - | 9.3 | 22.4 |
| combined | all of the above in one run | **19/20** | 199/200 | 250.9 | 22.92 | 0 | 0 / 0 | 20/20 | - | 9.5 | 18.4 |

Failed runs: 3
- uav_failure seed 38: found (missed ['T4'])
- double_failure seed 38: found (missed ['T4'])
- combined seed 34: found (missed ['T10'])
