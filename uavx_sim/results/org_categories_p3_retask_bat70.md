# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 247.6 | 22.89 | 0 | 0 / 0 | 10/10 | - | 5.8 | 14.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 268.8 | 22.21 | 0 | 0 / 0 | 10/10 | - | 5.7 | 14.0 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 280.5 | 22.21 | 0 | 0 / 0 | 10/10 | - | 5.5 | 13.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 262.8 | 22.55 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 256.0 | 22.92 | 0 | 0 / 0 | 10/10 | - | 5.8 | 14.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 261.7 | 22.92 | 0 | 0 / 0 | 10/10 | - | 6.0 | 14.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 265.1 | 21.82 | 0 | 0 / 0 | 10/10 | - | 6.1 | 14.7 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 245.8 | 22.97 | 0 | 0 / 0 | 10/10 | - | 6.0 | 14.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 251.9 | 22.92 | 0 | 0 / 0 | 10/10 | - | 6.2 | 15.6 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 249.6 | 23.25 | 0 | 0 / 0 | 10/10 | 244.1 | 6.4 | 15.6 |
| combined | all of the above in one run | **9/10** | 99/100 | 347.4 | 21.83 | 0 | 0 / 0 | 10/10 | 341.2 | 7.1 | 14.5 |

Failed runs: 1
- combined seed 5: found (missed ['T10'])
