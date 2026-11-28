# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 242.9 | 23.14 | 0 | 0 / 0 | 10/10 | - | 5.6 | 14.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 275.4 | 22.91 | 0 | 0 / 0 | 10/10 | - | 5.8 | 13.6 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 306.1 | 23.58 | 0 | 0 / 0 | 10/10 | - | 5.4 | 12.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 258.7 | 22.91 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 247.7 | 22.94 | 0 | 0 / 0 | 10/10 | - | 5.7 | 14.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 255.2 | 22.93 | 0 | 0 / 0 | 10/10 | - | 5.7 | 14.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 255.2 | 21.92 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 244.3 | 22.91 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 239.7 | 23.42 | 0 | 0 / 0 | 10/10 | - | 6.0 | 14.6 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 264.3 | 22.96 | 0 | 0 / 0 | 10/10 | 298.2 | 5.9 | 14.6 |
| combined | all of the above in one run | **10/10** | 100/100 | 316.8 | 22.54 | 0 | 0 / 0 | 10/10 | 355.5 | 6.8 | 14.3 |

Failed runs: 1
- uav_failure seed 2: found (missed ['T9'])
