# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 40 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **39/40** | 397/400 | 191.9 | 22.44 | 0 | 0 / 0 | 40/40 | - | 10.2 | 21.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **40/40** | 400/400 | 215.4 | 22.77 | 0 | 0 / 0 | 40/40 | - | 10.1 | 20.4 |
| double_failure | two hard failures, 400 s and 700 s | **39/40** | 399/400 | 235.2 | 22.81 | 0 | 0 / 0 | 40/40 | - | 9.4 | 19.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **39/40** | 399/400 | 215.8 | 22.93 | 0 | 0 / 0 | 40/40 | - | 9.4 | 20.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **39/40** | 397/400 | 191.7 | 22.44 | 0 | 0 / 0 | 40/40 | - | 10.0 | 21.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **40/40** | 400/400 | 195.6 | 22.83 | 0 | 0 / 0 | 40/40 | - | 10.9 | 22.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **40/40** | 400/400 | 203.0 | 22.88 | 0 | 0 / 0 | 40/40 | - | 11.4 | 22.6 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **40/40** | 400/400 | 192.1 | 22.83 | 0 | 0 / 0 | 40/40 | - | 10.1 | 21.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **40/40** | 400/400 | 193.9 | 22.91 | 0 | 0 / 0 | 40/40 | - | 9.3 | 22.0 |
| combined | all of the above in one run | **34/40** | 394/400 | 254.1 | 22.97 | 0 | 0 / 0 | 40/40 | - | 10.0 | 17.9 |

Failed runs: 10
- baseline seed 77: found (missed ['T6', 'T8', 'T9'])
- double_failure seed 69: found (missed ['T10'])
- failsafe_failure seed 52: found (missed ['T10'])
- uav_radio_outage seed 77: found (missed ['T6', 'T8', 'T9'])
- combined seed 42: found (missed ['T9'])
- combined seed 43: found (missed ['T7'])
- combined seed 56: found (missed ['T8'])
- combined seed 57: found (missed ['T9'])
- combined seed 78: found (missed ['T8'])
- combined seed 79: found (missed ['T9'])
