# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 40 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **40/40** | 400/400 | 192.4 | 22.88 | 0 | 0 / 0 | 40/40 | - | 9.9 | 21.9 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **40/40** | 400/400 | 216.8 | 22.99 | 0 | 0 / 0 | 40/40 | - | 10.2 | 21.1 |
| double_failure | two hard failures, 400 s and 700 s | **40/40** | 400/400 | 229.5 | 22.52 | 0 | 0 / 0 | 40/40 | - | 9.4 | 20.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **38/40** | 398/400 | 217.2 | 22.79 | 0 | 0 / 0 | 40/40 | - | 9.6 | 21.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **40/40** | 400/400 | 192.9 | 22.88 | 0 | 0 / 0 | 40/40 | - | 9.9 | 21.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **40/40** | 400/400 | 199.6 | 23.01 | 0 | 0 / 0 | 40/40 | - | 11.2 | 23.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **40/40** | 400/400 | 204.8 | 23.83 | 0 | 0 / 0 | 40/40 | - | 11.2 | 22.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **40/40** | 400/400 | 193.1 | 22.9 | 0 | 0 / 0 | 40/40 | - | 10.0 | 21.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **40/40** | 400/400 | 195.1 | 23.52 | 0 | 0 / 0 | 40/40 | - | 9.4 | 22.3 |
| combined | all of the above in one run | **31/40** | 391/400 | 253.3 | 22.81 | 0 | 0 / 0 | 40/40 | - | 9.4 | 18.1 |

Failed runs: 11
- failsafe_failure seed 52: found (missed ['T10'])
- failsafe_failure seed 77: found (missed ['T4'])
- combined seed 40: found (missed ['T8'])
- combined seed 43: found (missed ['T7'])
- combined seed 52: found (missed ['T10'])
- combined seed 56: found (missed ['T8'])
- combined seed 57: found (missed ['T9'])
- combined seed 66: found (missed ['T9'])
- combined seed 69: found (missed ['T10'])
- combined seed 73: found (missed ['T8'])
- combined seed 79: found (missed ['T9'])
