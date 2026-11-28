# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 251.8 | 22.94 | 0 | 0 / 0 | 10/10 | - | 6.1 | 13.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 280.7 | 23.02 | 0 | 0 / 0 | 10/10 | - | 5.9 | 13.3 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 292.6 | 10.32 | 0 | 0 / 0 | 10/10 | - | 5.9 | 12.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **8/10** | 98/100 | 248.0 | 22.99 | 0 | 0 / 0 | 10/10 | - | 5.9 | 13.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 240.0 | 22.9 | 0 | 0 / 0 | 10/10 | - | 6.0 | 13.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 249.3 | 22.92 | 0 | 0 / 0 | 10/10 | - | 6.1 | 13.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **9/10** | 100/100 | 253.1 | 19.46 | 1 | 0 / 0 | 10/10 | - | 6.4 | 14.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 245.7 | 22.9 | 0 | 0 / 0 | 10/10 | - | 6.1 | 13.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **9/10** | 99/100 | 235.3 | 22.99 | 0 | 0 / 0 | 10/10 | - | 6.2 | 14.3 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 240.8 | 22.9 | 0 | 0 / 0 | 10/10 | 263.3 | 6.4 | 14.4 |
| combined | all of the above in one run | **6/10** | 96/100 | 283.0 | 23.16 | 0 | 0 / 0 | 10/10 | 393.0 | 7.8 | 14.0 |

Failed runs: 9
- uav_failure seed 18: found (missed ['T10'])
- failsafe_failure seed 18: found (missed ['T10'])
- failsafe_failure seed 19: found (missed ['T10'])
- gcs_blackout seed 17: safe
- battery_fault seed 19: found (missed ['T10'])
- combined seed 10: found (missed ['T10'])
- combined seed 11: found (missed ['T8'])
- combined seed 12: found (missed ['T7'])
- combined seed 17: found (missed ['T10'])
