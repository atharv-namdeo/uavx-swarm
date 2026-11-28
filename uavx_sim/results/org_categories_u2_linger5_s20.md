# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 230.6 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.7 | 19.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 251.0 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.9 | 17.4 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 281.5 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.6 | 16.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 236.2 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.9 | 17.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 230.6 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.7 | 19.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 236.4 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.7 | 18.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 242.6 | 23.15 | 0 | 0 / 0 | 20/20 | - | 6.7 | 18.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 230.8 | 22.96 | 0 | 0 / 0 | 20/20 | - | 6.7 | 18.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 233.6 | 23.28 | 0 | 0 / 0 | 20/20 | - | 6.1 | 18.4 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 229.3 | 22.96 | 0 | 0 / 0 | 20/20 | 169.6 | 7.1 | 18.0 |
| combined | all of the above in one run | **15/20** | 194/200 | 300.2 | 22.89 | 0 | 0 / 0 | 20/20 | 271.7 | 8.4 | 16.5 |

Failed runs: 5
- combined seed 22: found (missed ['T10'])
- combined seed 23: found (missed ['T7'])
- combined seed 24: found (missed ['T8'])
- combined seed 25: found (missed ['T5'])
- combined seed 34: found (missed ['T10', 'T9'])
