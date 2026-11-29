# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 40 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **40/40** | 400/400 | 200.3 | 22.94 | 0 | 0 / 0 | 40/40 | - | 8.1 | 21.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **40/40** | 400/400 | 223.2 | 22.81 | 0 | 0 / 0 | 40/40 | - | 7.8 | 18.9 |
| double_failure | two hard failures, 400 s and 700 s | **40/40** | 400/400 | 230.2 | 22.81 | 0 | 0 / 0 | 40/40 | - | 7.3 | 17.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **40/40** | 400/400 | 233.7 | 22.82 | 0 | 0 / 0 | 40/40 | - | 7.7 | 19.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **40/40** | 400/400 | 197.1 | 22.82 | 0 | 0 / 0 | 40/40 | - | 6.7 | 19.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **40/40** | 400/400 | 205.2 | 22.84 | 0 | 0 / 0 | 40/40 | - | 7.0 | 19.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **40/40** | 400/400 | 206.7 | 22.87 | 0 | 0 / 0 | 40/40 | - | 8.5 | 21.4 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **40/40** | 400/400 | 202.4 | 22.82 | 0 | 0 / 0 | 40/40 | - | 8.0 | 20.7 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **40/40** | 400/400 | 197.4 | 22.83 | 0 | 0 / 0 | 40/40 | - | 6.5 | 20.0 |
| combined | all of the above in one run | **35/40** | 394/400 | 269.8 | 22.54 | 0 | 0 / 0 | 40/40 | - | 7.4 | 17.0 |

Failed runs: 5
- combined seed 52: found (missed ['T10'])
- combined seed 54: found (missed ['T10'])
- combined seed 66: found (missed ['T8', 'T9'])
- combined seed 78: found (missed ['T8'])
- combined seed 79: found (missed ['T9'])
