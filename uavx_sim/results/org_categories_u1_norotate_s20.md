# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 228.9 | 23.19 | 0 | 0 / 0 | 20/20 | - | 6.1 | 18.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 242.5 | 18.72 | 0 | 0 / 0 | 20/20 | - | 6.3 | 16.7 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 281.1 | 18.72 | 0 | 0 / 0 | 20/20 | - | 6.1 | 15.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 234.6 | 22.99 | 0 | 0 / 0 | 20/20 | - | 6.3 | 16.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 229.2 | 23.19 | 0 | 0 / 0 | 20/20 | - | 6.1 | 18.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 235.9 | 23.47 | 0 | 0 / 0 | 20/20 | - | 6.1 | 18.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 242.7 | 25.44 | 0 | 0 / 0 | 20/20 | - | 6.2 | 18.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 228.0 | 23.47 | 0 | 0 / 0 | 20/20 | - | 6.2 | 18.4 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 228.8 | 23.22 | 0 | 0 / 0 | 20/20 | - | 5.5 | 17.7 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 227.6 | 23.01 | 0 | 0 / 0 | 20/20 | 171.0 | 6.5 | 17.4 |
| combined | all of the above in one run | **19/20** | 199/200 | 289.7 | 18.94 | 0 | 0 / 0 | 20/20 | 447.2 | 8.0 | 16.0 |

Failed runs: 1
- combined seed 24: found (missed ['T8'])
