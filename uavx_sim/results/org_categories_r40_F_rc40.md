# Organiser test categories (R_COMM 40 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **9/10** | 98/100 | 349.8 | 22.93 | 0 | 0 / 0 | 10/10 | - | 7.3 | 20.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 406.9 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.4 | 20.0 |
| double_failure | two hard failures, 400 s and 700 s | **8/10** | 98/100 | 425.6 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.2 | 18.4 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 437.8 | 22.93 | 0 | 0 / 0 | 10/10 | - | 7.3 | 20.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **9/10** | 98/100 | 345.6 | 22.89 | 0 | 0 / 0 | 10/10 | - | 7.4 | 20.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **9/10** | 97/100 | 340.4 | 22.83 | 0 | 0 / 0 | 10/10 | - | 7.3 | 19.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **9/10** | 99/100 | 396.9 | 23.02 | 0 | 0 / 0 | 10/10 | - | 8.1 | 21.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 365.6 | 23.18 | 0 | 0 / 0 | 10/10 | - | 7.7 | 20.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 357.4 | 22.93 | 0 | 0 / 0 | 10/10 | - | 7.1 | 20.8 |
| combined | all of the above in one run | **4/10** | 94/100 | 407.5 | 12.78 | 0 | 0 / 0 | 10/10 | - | 6.9 | 17.2 |

Failed runs: 14
- baseline seed 41: found (missed ['T10', 'T8'])
- uav_failure seed 41: found (missed ['T8'])
- double_failure seed 43: found (missed ['T8'])
- double_failure seed 45: found (missed ['T5'])
- failsafe_failure seed 41: found (missed ['T8'])
- uav_radio_outage seed 41: found (missed ['T10', 'T8'])
- swarm_blackout seed 41: found (missed ['T1', 'T10', 'T8'])
- gcs_blackout seed 40: found (missed ['T6'])
- combined seed 42: found (missed ['T10'])
- combined seed 43: found (missed ['T10'])
- combined seed 44: found (missed ['T4'])
- combined seed 45: found (missed ['T5'])
- combined seed 47: found (missed ['T9'])
- combined seed 48: found (missed ['T7'])
