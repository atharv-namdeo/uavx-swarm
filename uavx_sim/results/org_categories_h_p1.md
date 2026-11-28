# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 247.1 | 22.99 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.9 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 268.8 | 23.1 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.8 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 279.7 | 13.35 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.3 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 263.7 | 23.14 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 243.8 | 22.92 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 244.8 | 22.95 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 244.2 | 22.92 | 0 | 0 / 0 | 10/10 | - | 5.8 | 14.1 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 257.2 | 22.5 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 244.6 | 22.98 | 0 | 0 / 0 | 10/10 | - | 5.8 | 14.3 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 237.6 | 23.07 | 0 | 0 / 0 | 10/10 | 241.5 | 6.0 | 14.3 |
| combined | all of the above in one run | **4/10** | 93/100 | 279.9 | 22.77 | 0 | 0 / 0 | 10/10 | 286.2 | 6.9 | 14.0 |

Failed runs: 7
- uav_failure seed 18: found (missed ['T10'])
- combined seed 11: priority
- combined seed 12: found (missed ['T7'])
- combined seed 14: found (missed ['T10', 'T7'])
- combined seed 15: found (missed ['T7', 'T9'])
- combined seed 16: priority
- combined seed 18: found (missed ['T10', 'T6'])
