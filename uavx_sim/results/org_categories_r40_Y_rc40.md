# Organiser test categories (R_COMM 40 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 197.3 | 22.61 | 0 | 0 / 0 | 10/10 | - | 7.5 | 21.0 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 223.3 | 22.97 | 0 | 0 / 0 | 10/10 | - | 7.4 | 18.9 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 226.0 | 22.97 | 0 | 0 / 0 | 10/10 | - | 6.8 | 17.5 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 225.1 | 22.42 | 0 | 0 / 0 | 10/10 | - | 7.4 | 19.3 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 192.5 | 22.58 | 0 | 0 / 0 | 10/10 | - | 6.4 | 19.1 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 203.3 | 22.58 | 0 | 0 / 0 | 10/10 | - | 6.7 | 19.6 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 212.9 | 22.61 | 0 | 0 / 0 | 10/10 | - | 7.7 | 20.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 200.4 | 22.61 | 0 | 0 / 0 | 10/10 | - | 7.5 | 20.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 194.1 | 22.11 | 0 | 0 / 0 | 10/10 | - | 6.2 | 19.8 |
| combined | all of the above in one run | **9/10** | 99/100 | 284.6 | 23.44 | 0 | 0 / 0 | 10/10 | - | 6.8 | 16.6 |

Failed runs: 1
- combined seed 43: found (missed ['T7'])
