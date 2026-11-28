# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 260.6 | 22.93 | 0 | 0 / 0 | 10/10 | - | 5.5 | 13.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 267.9 | 11.66 | 0 | 0 / 0 | 10/10 | - | 5.5 | 13.5 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 286.7 | 11.66 | 0 | 0 / 0 | 10/10 | - | 5.3 | 13.1 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 267.2 | 22.74 | 0 | 0 / 0 | 10/10 | - | 5.5 | 13.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 263.4 | 22.96 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 258.9 | 22.9 | 0 | 0 / 0 | 10/10 | - | 5.7 | 14.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 266.8 | 22.95 | 0 | 0 / 0 | 10/10 | - | 5.8 | 14.0 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 262.6 | 23.03 | 0 | 0 / 0 | 10/10 | - | 5.5 | 13.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 257.0 | 22.97 | 0 | 0 / 0 | 10/10 | - | 5.8 | 14.5 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 254.4 | 23.04 | 0 | 0 / 0 | 10/10 | 224.0 | 6.0 | 14.2 |
| combined | all of the above in one run | **9/10** | 99/100 | 282.0 | 11.66 | 0 | 0 / 0 | 10/10 | 323.5 | 7.1 | 14.5 |

Failed runs: 1
- combined seed 1: found (missed ['T7'])
