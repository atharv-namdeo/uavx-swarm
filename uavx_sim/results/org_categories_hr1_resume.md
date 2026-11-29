# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 223.6 | 23.1 | 0 | 0 / 0 | 20/20 | - | 7.1 | 19.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **19/20** | 199/200 | 265.9 | 24.96 | 0 | 0 / 0 | 20/20 | - | 7.3 | 19.1 |
| double_failure | two hard failures, 400 s and 700 s | **16/20** | 194/200 | 295.6 | 24.78 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.4 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **19/20** | 199/200 | 261.4 | 22.9 | 0 | 0 / 0 | 20/20 | - | 7.2 | 18.9 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 229.2 | 23.1 | 0 | 0 / 0 | 20/20 | - | 7.6 | 20.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 226.1 | 22.93 | 0 | 0 / 0 | 20/20 | - | 7.9 | 20.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 231.4 | 23.1 | 0 | 0 / 0 | 20/20 | - | 7.8 | 20.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 221.7 | 23.05 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.0 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 224.4 | 23.41 | 0 | 0 / 0 | 20/20 | - | 6.8 | 20.1 |
| combined | all of the above in one run | **16/20** | 195/200 | 309.9 | 23.26 | 0 | 0 / 0 | 20/20 | - | 7.8 | 17.9 |

Failed runs: 10
- uav_failure seed 33: found (missed ['T6'])
- double_failure seed 23: found (missed ['T7'])
- double_failure seed 25: found (missed ['T2'])
- double_failure seed 33: found (missed ['T10', 'T6', 'T7'])
- double_failure seed 39: found (missed ['T7'])
- failsafe_failure seed 33: found (missed ['T6'])
- combined seed 30: found (missed ['T8'])
- combined seed 33: found (missed ['T10'])
- combined seed 35: found (missed ['T10'])
- combined seed 39: found (missed ['T5', 'T7'])
