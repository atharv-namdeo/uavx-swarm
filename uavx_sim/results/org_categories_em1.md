# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 40 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **40/40** | 400/400 | 262.7 | 22.96 | 0 | 0 / 0 | 40/40 | - | 7.2 | 18.9 |
| double_failure | two hard failures, 400 s and 700 s | **38/40** | 397/400 | 290.9 | 22.96 | 0 | 0 / 0 | 40/40 | - | 7.2 | 18.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **40/40** | 400/400 | 249.9 | 23.03 | 0 | 0 / 0 | 40/40 | - | 7.3 | 19.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **40/40** | 400/400 | 233.5 | 22.98 | 0 | 0 / 0 | 40/40 | - | 6.8 | 19.9 |
| combined | all of the above in one run | **30/40** | 384/400 | 293.3 | 23.03 | 0 | 0 / 0 | 40/40 | - | 8.0 | 17.8 |

Failed runs: 12
- double_failure seed 11: found (missed ['T6', 'T8'])
- double_failure seed 33: found (missed ['T10'])
- combined seed 9: found (missed ['T10', 'T2'])
- combined seed 12: found (missed ['T7', 'T8', 'T9'])
- combined seed 15: found (missed ['T7', 'T9'])
- combined seed 19: found (missed ['T10'])
- combined seed 25: found (missed ['T10'])
- combined seed 27: found (missed ['T8'])
- combined seed 30: found (missed ['T3'])
- combined seed 33: found (missed ['T10', 'T7', 'T8'])
- combined seed 35: found (missed ['T10'])
- combined seed 37: found (missed ['T9'])
