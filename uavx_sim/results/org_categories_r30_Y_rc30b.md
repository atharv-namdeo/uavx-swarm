# Organiser test categories (R_COMM 30 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 207.2 | 26.56 | 0 | 0 / 0 | 10/10 | - | 6.2 | 22.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 100/100 | 215.6 | 29.47 | 0 | 0 / 0 | 9/10 | - | 5.8 | 20.4 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 230.4 | 27.92 | 0 | 0 / 0 | 10/10 | - | 5.8 | 17.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 100/100 | 209.1 | 29.69 | 0 | 0 / 0 | 9/10 | - | 5.8 | 20.7 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 207.2 | 26.56 | 0 | 0 / 0 | 10/10 | - | 6.2 | 22.0 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **9/10** | 100/100 | 213.8 | 27.7 | 0 | 0 / 0 | 9/10 | - | 6.2 | 22.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **9/10** | 100/100 | 215.1 | 26.56 | 0 | 0 / 0 | 9/10 | - | 6.3 | 22.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 207.6 | 27.96 | 0 | 0 / 0 | 10/10 | - | 6.1 | 22.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 208.2 | 26.69 | 0 | 0 / 0 | 10/10 | - | 4.9 | 18.0 |
| combined | all of the above in one run | **9/10** | 99/100 | 295.7 | 26.26 | 0 | 0 / 0 | 10/10 | - | 5.9 | 16.4 |

Failed runs: 5
- uav_failure seed 57: landed
- failsafe_failure seed 57: landed
- swarm_blackout seed 51: landed
- gcs_blackout seed 51: landed
- combined seed 54: found (missed ['T10'])
