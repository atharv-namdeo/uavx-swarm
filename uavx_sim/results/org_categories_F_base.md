# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 274.4 | 23.12 | 0 | 0 / 0 | 10/10 | - | 7.9 | 21.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 291.6 | 13.56 | 0 | 0 / 0 | 10/10 | - | 7.5 | 20.0 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 313.2 | 13.56 | 0 | 0 / 0 | 10/10 | - | 7.3 | 19.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 306.5 | 13.56 | 0 | 0 / 0 | 10/10 | - | 7.5 | 20.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 280.6 | 23.12 | 0 | 0 / 0 | 10/10 | - | 7.9 | 21.0 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 283.9 | 27.24 | 0 | 0 / 0 | 10/10 | - | 7.9 | 21.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 280.7 | 22.99 | 0 | 0 / 0 | 10/10 | - | 8.3 | 22.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 266.0 | 23.45 | 0 | 0 / 0 | 10/10 | - | 8.1 | 20.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **9/10** | 99/100 | 306.3 | 23.69 | 0 | 0 / 0 | 10/10 | - | 7.5 | 20.8 |
| combined | all of the above in one run | **5/10** | 94/100 | 315.0 | 13.56 | 0 | 0 / 0 | 10/10 | - | 7.5 | 16.8 |

Failed runs: 8
- double_failure seed 42: found (missed ['T9'])
- failsafe_failure seed 42: found (missed ['T7'])
- battery_fault seed 40: found (missed ['T10'])
- combined seed 43: found (missed ['T10'])
- combined seed 44: found (missed ['T4'])
- combined seed 45: found (missed ['T10'])
- combined seed 46: found (missed ['T7', 'T9'])
- combined seed 47: found (missed ['T4'])
