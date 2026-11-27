# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 251.9 | 22.94 | 0 | 0 / 0 | 10/10 | - | 5.3 | 14.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **8/10** | 98/100 | 278.3 | 22.92 | 0 | 0 / 0 | 10/10 | - | 5.2 | 13.8 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 323.6 | 11.56 | 0 | 0 / 0 | 10/10 | - | 4.8 | 13.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 271.3 | 22.99 | 0 | 0 / 0 | 10/10 | - | 5.4 | 13.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 250.4 | 22.94 | 0 | 0 / 0 | 10/10 | - | 5.4 | 14.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 283.2 | 22.9 | 0 | 0 / 0 | 10/10 | - | 5.6 | 14.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 287.0 | 22.94 | 0 | 0 / 0 | 10/10 | - | 5.7 | 14.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 256.1 | 22.95 | 0 | 0 / 0 | 10/10 | - | 5.3 | 13.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 267.4 | 22.9 | 0 | 0 / 0 | 10/10 | - | 5.3 | 14.3 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 277.3 | 22.94 | 0 | 0 / 0 | 10/10 | 451.4 | 5.8 | 16.8 |
| combined | all of the above in one run | **8/10** | 98/100 | 339.9 | 22.67 | 0 | 0 / 0 | 10/10 | 614.9 | 6.8 | 14.2 |

Failed runs: 5
- uav_failure seed 7: found (missed ['T9'])
- uav_failure seed 9: found (missed ['T10'])
- double_failure seed 9: found (missed ['T10'])
- combined seed 1: found (missed ['T10'])
- combined seed 8: found (missed ['T7'])
