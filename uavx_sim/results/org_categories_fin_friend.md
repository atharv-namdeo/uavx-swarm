# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 40 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **40/40** | 400/400 | 302.6 | 22.93 | 0 | 0 / 0 | 40/40 | - | 7.9 | 20.9 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **35/40** | 395/400 | 317.5 | 9.16 | 0 | 0 / 0 | 40/40 | - | 7.6 | 19.8 |
| double_failure | two hard failures, 400 s and 700 s | **33/40** | 393/400 | 341.9 | 9.16 | 0 | 0 / 0 | 40/40 | - | 7.4 | 18.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **35/40** | 395/400 | 330.4 | 13.56 | 0 | 0 / 0 | 40/40 | - | 7.5 | 19.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **40/40** | 400/400 | 301.0 | 22.9 | 0 | 0 / 0 | 40/40 | - | 8.0 | 20.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **40/40** | 400/400 | 311.3 | 22.95 | 0 | 0 / 0 | 40/40 | - | 7.9 | 21.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **40/40** | 400/400 | 316.1 | 22.99 | 0 | 0 / 0 | 40/40 | - | 8.2 | 21.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **39/40** | 399/400 | 304.2 | 23.04 | 0 | 0 / 0 | 40/40 | - | 8.0 | 20.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **39/40** | 399/400 | 309.8 | 22.97 | 0 | 0 / 0 | 40/40 | - | 7.5 | 20.6 |
| combined | all of the above in one run | **25/40** | 382/400 | 343.2 | 9.16 | 0 | 0 / 0 | 40/40 | - | 7.5 | 16.4 |

Failed runs: 34
- uav_failure seed 51: found (missed ['T2'])
- uav_failure seed 73: found (missed ['T5'])
- uav_failure seed 76: found (missed ['T5'])
- uav_failure seed 77: found (missed ['T9'])
- uav_failure seed 78: found (missed ['T6'])
- double_failure seed 42: found (missed ['T9'])
- double_failure seed 51: found (missed ['T2'])
- double_failure seed 53: found (missed ['T10'])
- double_failure seed 59: found (missed ['T9'])
- double_failure seed 73: found (missed ['T5'])
- double_failure seed 77: found (missed ['T9'])
- double_failure seed 79: found (missed ['T7'])
- failsafe_failure seed 42: found (missed ['T7'])
- failsafe_failure seed 51: found (missed ['T2'])
- failsafe_failure seed 76: found (missed ['T5'])
- failsafe_failure seed 77: found (missed ['T9'])
- failsafe_failure seed 78: found (missed ['T6'])
- packet_loss seed 70: found (missed ['T10'])
- battery_fault seed 40: found (missed ['T10'])
- combined seed 43: found (missed ['T10'])
- combined seed 44: found (missed ['T4'])
- combined seed 45: found (missed ['T10'])
- combined seed 46: found (missed ['T7', 'T9'])
- combined seed 47: found (missed ['T4'])
- combined seed 52: found (missed ['T10'])
- combined seed 53: found (missed ['T9'])
- combined seed 54: found (missed ['T8'])
- combined seed 59: found (missed ['T9'])
- combined seed 60: found (missed ['T9'])
- combined seed 62: found (missed ['T10'])
- combined seed 63: found (missed ['T8'])
- combined seed 71: found (missed ['T7'])
- combined seed 73: found (missed ['T5'])
- combined seed 79: found (missed ['T10', 'T6', 'T7'])
