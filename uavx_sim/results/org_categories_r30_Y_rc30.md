# Organiser test categories (R_COMM 30 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 212.6 | 28.13 | 0 | 0 / 0 | 10/10 | - | 6.3 | 24.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 100/100 | 244.1 | 27.9 | 0 | 0 / 0 | 9/10 | - | 5.8 | 19.6 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 241.0 | 28.83 | 0 | 0 / 0 | 10/10 | - | 5.5 | 16.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 241.0 | 28.83 | 0 | 0 / 0 | 10/10 | - | 5.8 | 19.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 212.6 | 28.13 | 0 | 0 / 0 | 10/10 | - | 6.3 | 24.0 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **9/10** | 100/100 | 230.4 | 26.37 | 0 | 0 / 0 | 9/10 | - | 6.0 | 23.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **9/10** | 99/100 | 232.6 | 28.13 | 0 | 0 / 0 | 10/10 | - | 6.1 | 23.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 208.4 | 28.5 | 0 | 0 / 0 | 10/10 | - | 6.1 | 23.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 197.9 | 28.69 | 0 | 0 / 0 | 10/10 | - | 4.8 | 18.8 |
| combined | all of the above in one run | **7/10** | 97/100 | 311.4 | 25.11 | 0 | 0 / 0 | 10/10 | - | 5.7 | 16.9 |

Failed runs: 6
- uav_failure seed 42: landed
- swarm_blackout seed 43: landed
- gcs_blackout seed 43: found (missed ['T10'])
- combined seed 40: found (missed ['T6'])
- combined seed 45: found (missed ['T10'])
- combined seed 46: found (missed ['T7'])
