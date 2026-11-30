# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 189.9 | 22.98 | 0 | 0 / 0 | 20/20 | - | 10.2 | 22.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 209.4 | 23.67 | 0 | 0 / 0 | 20/20 | - | 10.2 | 21.2 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 227.6 | 22.79 | 0 | 0 / 0 | 20/20 | - | 9.6 | 19.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 213.1 | 23.67 | 0 | 0 / 0 | 20/20 | - | 9.8 | 21.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 190.3 | 22.98 | 0 | 0 / 0 | 20/20 | - | 10.1 | 22.4 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 192.8 | 22.79 | 0 | 0 / 0 | 20/20 | - | 10.9 | 22.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 202.4 | 22.98 | 0 | 0 / 0 | 20/20 | - | 11.1 | 22.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 192.8 | 23.21 | 0 | 0 / 0 | 20/20 | - | 10.4 | 22.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 194.0 | 23.3 | 0 | 0 / 0 | 20/20 | - | 9.4 | 22.4 |
| combined | all of the above in one run | **17/20** | 197/200 | 239.3 | 22.96 | 0 | 0 / 0 | 20/20 | - | 9.6 | 18.6 |

Failed runs: 3
- combined seed 8: found (missed ['T8'])
- combined seed 12: found (missed ['T7'])
- combined seed 15: found (missed ['T10'])
