# Organiser test categories (R_COMM 100 m, R_SAFE 30 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 181.9 | 33.06 | 0 | 0 / 0 | 10/10 | - | 10.5 | 22.6 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 204.2 | 36.33 | 0 | 0 / 0 | 10/10 | - | 10.2 | 20.9 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 205.1 | 33.59 | 0 | 0 / 0 | 10/10 | - | 9.5 | 20.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 201.4 | 31.5 | 0 | 0 / 0 | 10/10 | - | 10.3 | 22.0 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 180.3 | 33.21 | 0 | 0 / 0 | 10/10 | - | 9.3 | 21.6 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 193.5 | 33.21 | 0 | 0 / 0 | 10/10 | - | 9.7 | 22.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 200.0 | 33.17 | 0 | 0 / 0 | 10/10 | - | 11.0 | 23.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 183.4 | 32.87 | 0 | 0 / 0 | 10/10 | - | 10.5 | 22.2 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 178.6 | 33.05 | 0 | 0 / 0 | 10/10 | - | 8.8 | 21.9 |
| combined | all of the above in one run | **9/10** | 99/100 | 281.0 | 32.53 | 0 | 0 / 0 | 10/10 | - | 10.0 | 18.6 |

Failed runs: 1
- combined seed 49: found (missed ['T9'])
