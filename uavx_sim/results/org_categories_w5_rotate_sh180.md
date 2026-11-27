# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 279.7 | 23.19 | 0 | 0 / 0 | 10/10 | - | 7.1 | 16.4 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 283.6 | 25.21 | 0 | 0 / 0 | 10/10 | - | 6.8 | 14.2 |
| double_failure | two hard failures, 400 s and 700 s | **9/10** | 99/100 | 272.9 | 25.21 | 0 | 0 / 0 | 10/10 | - | 6.5 | 13.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 275.3 | 25.21 | 0 | 0 / 0 | 10/10 | - | 6.9 | 14.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 259.9 | 25.21 | 0 | 0 / 0 | 10/10 | - | 7.1 | 16.5 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **9/10** | 99/100 | 262.6 | 22.96 | 0 | 0 / 0 | 10/10 | - | 7.1 | 16.3 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 297.4 | 22.93 | 0 | 0 / 0 | 10/10 | - | 7.3 | 16.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 276.3 | 23.1 | 0 | 0 / 0 | 10/10 | - | 7.1 | 16.1 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 276.4 | 23.34 | 0 | 0 / 0 | 10/10 | - | 7.2 | 16.7 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 276.2 | 23.18 | 0 | 0 / 0 | 10/10 | 406.9 | 7.5 | 17.2 |
| combined | all of the above in one run | **7/10** | 97/100 | 311.8 | 18.69 | 0 | 0 / 0 | 10/10 | 435.5 | 7.2 | 13.2 |

Failed runs: 5
- double_failure seed 7: found (missed ['T8'])
- swarm_blackout seed 7: found (missed ['T8'])
- combined seed 4: found (missed ['T9'])
- combined seed 5: found (missed ['T10'])
- combined seed 6: found (missed ['T9'])
