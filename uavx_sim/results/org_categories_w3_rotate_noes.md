# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 246.0 | 22.93 | 0 | 0 / 0 | 10/10 | - | 5.2 | 13.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 265.6 | 22.95 | 0 | 0 / 0 | 10/10 | - | 5.2 | 12.7 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 281.8 | 23.12 | 0 | 0 / 0 | 10/10 | - | 5.0 | 12.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 266.1 | 23.01 | 0 | 0 / 0 | 10/10 | - | 5.3 | 12.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 251.9 | 22.97 | 0 | 0 / 0 | 10/10 | - | 5.3 | 13.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 267.7 | 22.97 | 0 | 0 / 0 | 10/10 | - | 5.3 | 13.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 269.9 | 23.03 | 0 | 0 / 0 | 10/10 | - | 5.4 | 13.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 256.3 | 22.91 | 0 | 0 / 0 | 10/10 | - | 5.2 | 12.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 257.1 | 22.97 | 0 | 0 / 0 | 10/10 | - | 5.3 | 13.6 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 279.7 | 23.12 | 0 | 0 / 0 | 10/10 | 360.5 | 5.8 | 15.3 |
| combined | all of the above in one run | **8/10** | 97/100 | 317.4 | 22.9 | 0 | 0 / 0 | 10/10 | 409.9 | 6.2 | 13.2 |

Failed runs: 2
- combined seed 4: found (missed ['T9'])
- combined seed 5: found (missed ['T10', 'T9'])
