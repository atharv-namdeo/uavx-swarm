# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 193.7 | 22.84 | 0 | 0 / 0 | 20/20 | - | 8.0 | 21.3 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 213.3 | 22.78 | 0 | 0 / 0 | 20/20 | - | 7.5 | 19.2 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 224.9 | 22.84 | 0 | 0 / 0 | 20/20 | - | 7.3 | 18.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 216.0 | 22.37 | 0 | 0 / 0 | 20/20 | - | 7.7 | 20.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 193.3 | 22.84 | 0 | 0 / 0 | 20/20 | - | 6.9 | 19.7 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 200.0 | 22.84 | 0 | 0 / 0 | 20/20 | - | 7.0 | 19.7 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 206.9 | 22.84 | 0 | 0 / 0 | 20/20 | - | 8.2 | 21.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 193.2 | 22.82 | 0 | 0 / 0 | 20/20 | - | 8.0 | 20.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 192.5 | 22.84 | 0 | 0 / 0 | 20/20 | - | 6.8 | 20.6 |
| combined | all of the above in one run | **16/20** | 195/200 | 235.2 | 22.78 | 0 | 0 / 0 | 20/20 | - | 7.5 | 17.3 |

Failed runs: 4
- combined seed 0: found (missed ['T8', 'T9'])
- combined seed 6: found (missed ['T8'])
- combined seed 8: found (missed ['T8'])
- combined seed 12: found (missed ['T7'])
