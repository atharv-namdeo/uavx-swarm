# Organiser test categories (R_COMM 30 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 206.8 | 28.71 | 0 | 0 / 0 | 10/10 | - | 6.2 | 22.5 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 216.2 | 28.71 | 0 | 0 / 0 | 10/10 | - | 5.9 | 20.5 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 229.4 | 27.92 | 0 | 0 / 0 | 10/10 | - | 5.8 | 17.6 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 208.8 | 28.71 | 0 | 0 / 0 | 10/10 | - | 5.9 | 20.8 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 206.8 | 28.71 | 0 | 0 / 0 | 10/10 | - | 6.2 | 22.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 214.4 | 28.71 | 0 | 0 / 0 | 10/10 | - | 6.1 | 22.4 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 215.5 | 28.16 | 0 | 0 / 0 | 10/10 | - | 6.2 | 22.4 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 206.7 | 28.71 | 0 | 0 / 0 | 10/10 | - | 6.1 | 22.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 208.5 | 28.71 | 0 | 0 / 0 | 10/10 | - | 4.8 | 18.2 |
| combined | all of the above in one run | **8/10** | 98/100 | 302.0 | 26.33 | 0 | 0 / 0 | 10/10 | - | 5.9 | 16.3 |

Failed runs: 2
- combined seed 54: found (missed ['T10'])
- combined seed 59: found (missed ['T10'])
