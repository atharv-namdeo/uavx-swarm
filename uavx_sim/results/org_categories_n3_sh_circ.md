# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 278.9 | 23.71 | 0 | 0 / 0 | 10/10 | - | 8.9 | 19.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 294.6 | 17.84 | 0 | 0 / 0 | 10/10 | - | 8.5 | 17.4 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 290.5 | 17.84 | 0 | 0 / 0 | 10/10 | - | 8.2 | 15.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 293.6 | 23.59 | 0 | 0 / 0 | 10/10 | - | 8.5 | 17.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **9/10** | 99/100 | 266.1 | 24.12 | 0 | 0 / 0 | 10/10 | - | 9.2 | 19.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 295.9 | 23.13 | 0 | 0 / 0 | 10/10 | - | 9.3 | 20.0 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 316.0 | 22.29 | 0 | 0 / 0 | 10/10 | - | 9.3 | 19.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 278.9 | 23.38 | 0 | 0 / 0 | 10/10 | - | 9.3 | 19.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 280.2 | 22.86 | 0 | 0 / 0 | 10/10 | - | 8.5 | 19.1 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 274.1 | 23.12 | 0 | 0 / 0 | 10/10 | 199.5 | 9.1 | 19.5 |
| combined | all of the above in one run | **6/10** | 97/100 | 316.9 | 17.85 | 0 | 0 / 0 | 10/10 | 360.7 | 8.4 | 14.4 |

Failed runs: 5
- uav_radio_outage seed 9: found (missed ['T2'])
- combined seed 1: found (missed ['T7'])
- combined seed 3: priority
- combined seed 5: found (missed ['T10'])
- combined seed 6: found (missed ['T5'])
