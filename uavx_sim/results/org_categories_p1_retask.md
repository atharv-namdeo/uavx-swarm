# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 251.7 | 23.07 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 269.4 | 22.21 | 0 | 0 / 0 | 10/10 | - | 5.5 | 13.5 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 268.2 | 22.21 | 0 | 0 / 0 | 10/10 | - | 5.3 | 13.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 262.0 | 22.94 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 254.5 | 23.07 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 264.0 | 22.91 | 0 | 0 / 0 | 10/10 | - | 5.8 | 13.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 274.8 | 22.13 | 0 | 0 / 0 | 10/10 | - | 6.0 | 14.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 250.8 | 23.09 | 0 | 0 / 0 | 10/10 | - | 5.8 | 13.7 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 256.6 | 22.95 | 0 | 0 / 0 | 10/10 | - | 6.0 | 14.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 240.8 | 22.93 | 0 | 0 / 0 | 10/10 | 213.0 | 6.0 | 14.3 |
| combined | all of the above in one run | **7/10** | 97/100 | 284.0 | 22.03 | 0 | 0 / 0 | 10/10 | 270.6 | 7.1 | 14.3 |

Failed runs: 4
- double_failure seed 3: found (missed ['T10'])
- combined seed 2: found (missed ['T9'])
- combined seed 3: found (missed ['T9'])
- combined seed 4: found (missed ['T6'])
