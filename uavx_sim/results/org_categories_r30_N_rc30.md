# Organiser test categories (R_COMM 30 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 216.7 | 22.79 | 0 | 0 / 0 | 10/10 | - | 6.3 | 24.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 241.0 | 23.01 | 0 | 0 / 0 | 10/10 | - | 5.7 | 19.6 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 243.5 | 22.58 | 0 | 0 / 0 | 10/10 | - | 5.7 | 16.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 234.0 | 22.69 | 0 | 0 / 0 | 10/10 | - | 5.7 | 19.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 216.7 | 22.79 | 0 | 0 / 0 | 10/10 | - | 6.3 | 24.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 230.6 | 22.79 | 0 | 0 / 0 | 10/10 | - | 6.0 | 23.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **8/10** | 99/100 | 245.3 | 17.33 | 1 | 0 / 0 | 10/10 | - | 5.9 | 22.2 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 216.7 | 22.84 | 0 | 0 / 0 | 10/10 | - | 6.2 | 23.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 199.1 | 22.89 | 0 | 0 / 0 | 10/10 | - | 4.8 | 18.8 |
| combined | all of the above in one run | **6/10** | 96/100 | 307.1 | 22.54 | 0 | 0 / 0 | 9/10 | - | 5.4 | 15.6 |

Failed runs: 6
- gcs_blackout seed 43: found (missed ['T10'])
- gcs_blackout seed 44: safe
- combined seed 40: found (missed ['T6'])
- combined seed 42: landed
- combined seed 44: found (missed ['T10', 'T9'])
- combined seed 46: found (missed ['T7'])
