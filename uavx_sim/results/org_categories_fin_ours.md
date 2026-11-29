# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 40 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **40/40** | 400/400 | 234.9 | 22.91 | 0 | 0 / 0 | 40/40 | - | 6.9 | 19.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **40/40** | 400/400 | 271.5 | 23.31 | 0 | 0 / 0 | 40/40 | - | 7.3 | 18.8 |
| double_failure | two hard failures, 400 s and 700 s | **40/40** | 400/400 | 285.0 | 23.03 | 0 | 0 / 0 | 40/40 | - | 7.1 | 18.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **40/40** | 400/400 | 271.0 | 23.31 | 0 | 0 / 0 | 40/40 | - | 6.9 | 18.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **40/40** | 400/400 | 237.3 | 22.91 | 0 | 0 / 0 | 40/40 | - | 7.0 | 19.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **39/40** | 399/400 | 258.2 | 23.56 | 0 | 0 / 0 | 40/40 | - | 7.8 | 20.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **39/40** | 399/400 | 259.9 | 22.92 | 0 | 0 / 0 | 40/40 | - | 7.8 | 20.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **40/40** | 400/400 | 238.9 | 22.92 | 0 | 0 / 0 | 40/40 | - | 6.9 | 18.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **40/40** | 400/400 | 245.1 | 23.96 | 0 | 0 / 0 | 40/40 | - | 6.8 | 20.0 |
| combined | all of the above in one run | **32/40** | 391/400 | 311.8 | 22.91 | 0 | 0 / 0 | 40/40 | - | 7.8 | 17.8 |

Failed runs: 10
- swarm_blackout seed 78: found (missed ['T8'])
- gcs_blackout seed 78: found (missed ['T8'])
- combined seed 40: found (missed ['T8'])
- combined seed 42: found (missed ['T9'])
- combined seed 43: found (missed ['T10'])
- combined seed 54: found (missed ['T8'])
- combined seed 69: found (missed ['T10'])
- combined seed 72: found (missed ['T6'])
- combined seed 76: found (missed ['T10', 'T5'])
- combined seed 78: found (missed ['T8'])
