# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 242.3 | 22.89 | 0 | 0 / 0 | 10/10 | - | 6.1 | 13.7 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 263.3 | 13.46 | 0 | 0 / 0 | 10/10 | - | 5.8 | 13.3 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 276.8 | 13.46 | 0 | 0 / 0 | 10/10 | - | 5.7 | 12.9 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 263.9 | 23.02 | 0 | 0 / 0 | 10/10 | - | 5.9 | 13.4 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 243.8 | 22.89 | 0 | 0 / 0 | 10/10 | - | 6.0 | 13.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 262.4 | 22.97 | 0 | 0 / 0 | 10/10 | - | 6.2 | 14.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 273.9 | 23.24 | 0 | 0 / 0 | 10/10 | - | 6.3 | 13.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 250.4 | 22.77 | 0 | 0 / 0 | 10/10 | - | 6.0 | 13.5 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 250.3 | 22.89 | 0 | 0 / 0 | 10/10 | - | 6.2 | 14.4 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 247.2 | 23.09 | 0 | 0 / 0 | 10/10 | 244.6 | 6.2 | 14.2 |
| combined | all of the above in one run | **9/10** | 99/100 | 288.5 | 12.2 | 0 | 0 / 0 | 10/10 | 358.1 | 7.7 | 14.3 |

Failed runs: 1
- combined seed 1: found (missed ['T7'])
