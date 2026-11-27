# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 319.3 | 23.03 | 0 | 0 / 0 | 10/10 | - | 4.7 | 19.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 333.2 | 14.8 | 0 | 0 / 0 | 10/10 | - | 4.8 | 17.9 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 362.9 | 14.8 | 0 | 0 / 0 | 10/10 | - | 4.8 | 16.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 337.4 | 22.93 | 0 | 0 / 0 | 10/10 | - | 4.8 | 17.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 320.0 | 22.95 | 0 | 0 / 0 | 10/10 | - | 4.8 | 20.1 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 322.7 | 22.97 | 0 | 0 / 0 | 10/10 | - | 4.8 | 19.5 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 319.6 | 21.11 | 0 | 0 / 0 | 10/10 | - | 4.9 | 19.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 339.5 | 22.92 | 0 | 0 / 0 | 10/10 | - | 4.8 | 19.7 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **9/10** | 99/100 | 305.2 | 23.01 | 0 | 0 / 0 | 10/10 | - | 4.8 | 19.7 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 307.3 | 22.96 | 0 | 0 / 0 | 10/10 | 164.6 | 5.0 | 18.9 |
| combined | all of the above in one run | **8/10** | 99/100 | 372.6 | 19.49 | 0 | 0 / 0 | 10/10 | 329.6 | 5.7 | 16.8 |

Failed runs: 4
- failsafe_failure seed 0: found (missed ['T8'])
- battery_fault seed 2: found (missed ['T9'])
- combined seed 5: priority
- combined seed 9: found (missed ['T2'])
