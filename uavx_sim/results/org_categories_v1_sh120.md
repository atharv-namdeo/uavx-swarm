# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 277.7 | 23.12 | 0 | 0 / 0 | 10/10 | - | 8.7 | 19.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 274.8 | 22.94 | 0 | 0 / 0 | 10/10 | - | 8.1 | 16.5 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 286.7 | 22.93 | 0 | 0 / 0 | 10/10 | - | 7.7 | 14.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 261.6 | 22.94 | 0 | 0 / 0 | 10/10 | - | 8.1 | 16.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 274.2 | 22.93 | 0 | 0 / 0 | 10/10 | - | 8.7 | 19.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 273.3 | 23.19 | 0 | 0 / 0 | 10/10 | - | 8.6 | 19.2 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 296.3 | 23.02 | 0 | 0 / 0 | 10/10 | - | 8.5 | 18.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 281.4 | 23.04 | 0 | 0 / 0 | 10/10 | - | 8.6 | 18.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 276.4 | 22.97 | 0 | 0 / 0 | 10/10 | - | 8.2 | 18.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 276.8 | 22.96 | 0 | 0 / 0 | 10/10 | 286.3 | 8.6 | 18.9 |
| combined | all of the above in one run | **9/10** | 99/100 | 327.6 | 22.75 | 0 | 0 / 0 | 10/10 | 532.3 | 7.3 | 13.1 |

Failed runs: 1
- combined seed 4: found (missed ['T9'])
