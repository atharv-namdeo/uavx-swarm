# Organiser test categories (R_COMM 30 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 225.7 | 22.81 | 0 | 0 / 0 | 10/10 | - | 6.0 | 23.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 241.2 | 22.92 | 0 | 0 / 0 | 10/10 | - | 5.7 | 19.7 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 246.9 | 23.08 | 0 | 0 / 0 | 10/10 | - | 5.5 | 17.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 242.3 | 22.92 | 0 | 0 / 0 | 10/10 | - | 5.7 | 19.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 225.7 | 22.81 | 0 | 0 / 0 | 10/10 | - | 6.0 | 23.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 245.9 | 22.82 | 0 | 0 / 0 | 10/10 | - | 6.1 | 23.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 238.1 | 22.57 | 0 | 0 / 0 | 10/10 | - | 5.9 | 22.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 222.2 | 22.85 | 0 | 0 / 0 | 10/10 | - | 6.2 | 23.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 203.5 | 23.02 | 0 | 0 / 0 | 10/10 | - | 4.6 | 18.2 |
| combined | all of the above in one run | **7/10** | 97/100 | 285.3 | 22.54 | 0 | 0 / 0 | 10/10 | - | 5.7 | 16.5 |

Failed runs: 3
- combined seed 42: found (missed ['T9'])
- combined seed 46: found (missed ['T9'])
- combined seed 47: found (missed ['T7'])
