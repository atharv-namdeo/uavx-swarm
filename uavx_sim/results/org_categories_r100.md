# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 274.4 | 26.66 | 0 | 0 / 0 | 10/10 | - | 12.0 | 26.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 322.9 | 24.47 | 0 | 0 / 0 | 10/10 | - | 11.4 | 21.0 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 347.8 | 19.92 | 0 | 0 / 0 | 10/10 | - | 10.2 | 19.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 300.9 | 23.58 | 0 | 0 / 0 | 10/10 | - | 11.5 | 20.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 275.3 | 26.66 | 0 | 0 / 0 | 10/10 | - | 12.2 | 26.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **9/10** | 99/100 | 294.9 | 27.32 | 0 | 0 / 0 | 10/10 | - | 12.3 | 26.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **9/10** | 99/100 | 302.7 | 29.64 | 0 | 0 / 0 | 10/10 | - | 12.5 | 26.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **9/10** | 99/100 | 273.3 | 23.58 | 0 | 0 / 0 | 10/10 | - | 12.0 | 26.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **9/10** | 99/100 | 271.0 | 23.0 | 0 | 0 / 0 | 10/10 | - | 11.1 | 26.0 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 280.5 | 27.72 | 0 | 0 / 0 | 10/10 | 147.2 | 12.6 | 25.7 |
| combined | all of the above in one run | **3/10** | 93/100 | 342.4 | 10.79 | 0 | 0 / 0 | 10/10 | 200.5 | 11.1 | 19.6 |

Failed runs: 12
- double_failure seed 9: found (missed ['T8'])
- swarm_blackout seed 9: found (missed ['T2'])
- gcs_blackout seed 9: found (missed ['T2'])
- packet_loss seed 0: found (missed ['T8'])
- battery_fault seed 0: found (missed ['T8'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 1: found (missed ['T10'])
- combined seed 2: found (missed ['T7'])
- combined seed 3: priority
- combined seed 5: found (missed ['T10'])
- combined seed 6: found (missed ['T4'])
- combined seed 9: found (missed ['T8'])
