# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 20 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **20/20** | 200/200 | 223.8 | 22.52 | 0 | 0 / 0 | 20/20 | - | 6.0 | 13.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **20/20** | 200/200 | 237.6 | 22.52 | 0 | 0 / 0 | 20/20 | - | 5.9 | 13.4 |
| double_failure | two hard failures, 400 s and 700 s | **20/20** | 200/200 | 259.6 | 22.52 | 0 | 0 / 0 | 20/20 | - | 5.8 | 12.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **20/20** | 200/200 | 239.4 | 22.52 | 0 | 0 / 0 | 20/20 | - | 6.0 | 13.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **20/20** | 200/200 | 227.6 | 22.52 | 0 | 0 / 0 | 20/20 | - | 6.0 | 13.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **20/20** | 200/200 | 229.4 | 22.52 | 0 | 0 / 0 | 20/20 | - | 6.0 | 13.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **20/20** | 200/200 | 236.3 | 22.52 | 0 | 0 / 0 | 20/20 | - | 6.1 | 13.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **20/20** | 200/200 | 228.1 | 22.52 | 0 | 0 / 0 | 20/20 | - | 6.0 | 13.3 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **20/20** | 200/200 | 233.3 | 22.52 | 0 | 0 / 0 | 20/20 | - | 6.2 | 14.1 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **20/20** | 200/200 | 235.6 | 22.52 | 0 | 0 / 0 | 20/20 | 245.7 | 6.2 | 14.2 |
| combined | all of the above in one run | **18/20** | 198/200 | 273.4 | 22.52 | 0 | 0 / 0 | 20/20 | 367.6 | 7.4 | 13.9 |

Failed runs: 2
- combined seed 12: found (missed ['T7'])
- combined seed 18: found (missed ['T10'])
