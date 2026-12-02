# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 278.6 | 25.24 | 0 | 0 / 0 | 10/10 | - | 7.9 | 20.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 299.3 | 23.03 | 0 | 0 / 0 | 10/10 | - | 7.6 | 19.7 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 332.1 | 11.64 | 0 | 0 / 0 | 10/10 | - | 7.0 | 18.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 299.3 | 23.03 | 0 | 0 / 0 | 10/10 | - | 7.5 | 19.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 291.5 | 26.12 | 0 | 0 / 0 | 10/10 | - | 8.1 | 20.8 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 288.5 | 22.95 | 0 | 0 / 0 | 10/10 | - | 7.9 | 20.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 308.9 | 22.95 | 0 | 0 / 0 | 10/10 | - | 8.4 | 21.3 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 269.8 | 23.0 | 0 | 0 / 0 | 10/10 | - | 8.0 | 20.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **9/10** | 99/100 | 281.2 | 23.0 | 0 | 0 / 0 | 10/10 | - | 7.4 | 20.1 |
| combined | all of the above in one run | **7/10** | 96/100 | 306.3 | 22.77 | 0 | 0 / 0 | 10/10 | - | 7.5 | 16.3 |

Failed runs: 4
- battery_fault seed 0: found (missed ['T8'])
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 5: found (missed ['T10'])
- combined seed 9: found (missed ['T8'])
