# Organiser test categories (R_COMM 40 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 228.4 | 25.2 | 0 | 0 / 0 | 10/10 | - | 6.5 | 19.1 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 268.7 | 25.2 | 0 | 0 / 0 | 10/10 | - | 6.8 | 19.0 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 297.7 | 25.2 | 0 | 0 / 0 | 10/10 | - | 6.4 | 18.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 260.0 | 24.2 | 0 | 0 / 0 | 10/10 | - | 6.2 | 17.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 228.2 | 25.2 | 0 | 0 / 0 | 10/10 | - | 6.5 | 19.0 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 242.5 | 24.75 | 0 | 0 / 0 | 10/10 | - | 7.4 | 20.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 248.3 | 22.88 | 0 | 0 / 0 | 10/10 | - | 7.3 | 20.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 234.9 | 25.25 | 0 | 0 / 0 | 10/10 | - | 6.6 | 18.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 233.2 | 23.23 | 0 | 0 / 0 | 10/10 | - | 6.2 | 19.9 |
| combined | all of the above in one run | **7/10** | 97/100 | 323.0 | 18.91 | 1 | 0 / 0 | 10/10 | - | 7.2 | 17.2 |

Failed runs: 3
- combined seed 40: found (missed ['T8'])
- combined seed 42: found (missed ['T9'])
- combined seed 44: safe, found (missed ['T1'])
