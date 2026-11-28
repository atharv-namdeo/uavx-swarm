# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 281.5 | 23.12 | 0 | 0 / 0 | 20/20 | - | 7.8 | 24.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 311.4 | 22.98 | 0 | 0 / 0 | 20/20 | - | 7.6 | 18.9 |
| double_failure | two hard failures, 400 s and 700 s | **16/20** | 195/200 | 328.1 | 23.19 | 0 | 0 / 0 | 20/20 | - | 7.0 | 17.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 290.1 | 23.14 | 0 | 0 / 0 | 20/20 | - | 7.5 | 18.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 280.3 | 23.17 | 0 | 0 / 0 | 20/20 | - | 7.8 | 24.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 297.6 | 22.96 | 0 | 0 / 0 | 20/20 | - | 7.9 | 24.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 306.6 | 23.07 | 0 | 0 / 0 | 20/20 | - | 7.9 | 23.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 288.0 | 23.01 | 0 | 0 / 0 | 20/20 | - | 7.8 | 24.4 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 273.0 | 22.95 | 0 | 0 / 0 | 20/20 | - | 7.0 | 23.9 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 278.3 | 23.75 | 0 | 0 / 0 | 20/20 | 177.3 | 8.2 | 23.3 |
| combined | all of the above in one run | **7/20** | 183/200 | 326.6 | 23.02 | 0 | 0 / 0 | 20/20 | 265.6 | 7.4 | 17.7 |

Failed runs: 17
- double_failure seed 26: found (missed ['T5', 'T8'])
- double_failure seed 27: found (missed ['T8'])
- double_failure seed 33: found (missed ['T5'])
- double_failure seed 35: found (missed ['T6'])
- combined seed 22: found, priority (missed ['T10'])
- combined seed 23: found (missed ['T3', 'T7', 'T8'])
- combined seed 24: found (missed ['T10'])
- combined seed 26: found (missed ['T8'])
- combined seed 27: found (missed ['T9'])
- combined seed 28: found (missed ['T7'])
- combined seed 29: found (missed ['T10', 'T9'])
- combined seed 30: found (missed ['T8'])
- combined seed 33: priority
- combined seed 34: found (missed ['T10', 'T9'])
- combined seed 35: found (missed ['T6'])
- combined seed 37: found (missed ['T9'])
- combined seed 38: found (missed ['T10', 'T5'])
