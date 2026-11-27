# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 271.1 | 22.97 | 0 | 0 / 0 | 10/10 | - | 7.2 | 22.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 292.9 | 26.94 | 0 | 0 / 0 | 10/10 | - | 6.8 | 16.8 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 303.8 | 23.39 | 0 | 0 / 0 | 10/10 | - | 6.4 | 15.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 289.1 | 22.98 | 0 | 0 / 0 | 10/10 | - | 6.9 | 16.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 275.0 | 22.99 | 0 | 0 / 0 | 10/10 | - | 7.2 | 22.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 279.5 | 24.23 | 0 | 0 / 0 | 10/10 | - | 7.2 | 22.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 280.4 | 27.09 | 0 | 0 / 0 | 10/10 | - | 7.2 | 21.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 271.9 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.2 | 22.4 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 286.9 | 25.16 | 0 | 0 / 0 | 10/10 | - | 6.8 | 22.0 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 273.6 | 22.97 | 0 | 0 / 0 | 10/10 | 153.0 | 7.6 | 21.6 |
| combined | all of the above in one run | **8/10** | 98/100 | 334.2 | 13.58 | 0 | 0 / 0 | 10/10 | 405.8 | 7.3 | 14.5 |

Failed runs: 2
- combined seed 3: found (missed ['T8'])
- combined seed 5: found (missed ['T10'])
