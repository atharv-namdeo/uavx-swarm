# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 161.4 | 22.87 | 0 | 0 / 0 | 20/20 | - | 7.7 | 21.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 187.6 | 22.65 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.9 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 207.4 | 22.78 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 180.7 | 22.65 | 0 | 0 / 0 | 20/20 | - | 7.6 | 19.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 163.1 | 22.88 | 0 | 0 / 0 | 20/20 | - | 7.1 | 20.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 167.4 | 22.85 | 0 | 0 / 0 | 20/20 | - | 6.7 | 20.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 171.7 | 22.77 | 0 | 0 / 0 | 20/20 | - | 7.7 | 20.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 163.6 | 22.68 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 163.3 | 22.87 | 0 | 0 / 0 | 20/20 | - | 6.5 | 20.5 |
| combined | all of the above in one run | **17/20** | 196/200 | 222.4 | 22.67 | 0 | 0 / 0 | 20/20 | - | 7.0 | 16.8 |

Failed runs: 3
- combined seed 29: found (missed ['T10'])
- combined seed 33: found (missed ['T8'])
- combined seed 38: found (missed ['T2', 'T4'])
