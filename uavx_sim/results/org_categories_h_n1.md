# Organiser test categories (R_COMM 50 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 248.1 | 23.25 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.8 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **9/10** | 99/100 | 285.1 | 22.91 | 0 | 0 / 0 | 10/10 | - | 5.5 | 13.3 |
| double_failure | two hard failures, 400 s and 700 s | **10/10** | 100/100 | 299.2 | 23.13 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.2 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **9/10** | 99/100 | 273.1 | 13.98 | 0 | 0 / 0 | 10/10 | - | 5.6 | 13.5 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 257.1 | 23.25 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.9 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 242.6 | 22.77 | 0 | 0 / 0 | 10/10 | - | 5.7 | 14.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 247.6 | 23.41 | 0 | 0 / 0 | 10/10 | - | 5.8 | 13.9 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 250.3 | 22.95 | 0 | 0 / 0 | 10/10 | - | 5.7 | 13.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 252.4 | 23.01 | 0 | 0 / 0 | 10/10 | - | 5.8 | 14.2 |
| new_priority_task | high-priority regions announced at 500 s and 1200 s | **10/10** | 100/100 | 259.3 | 22.92 | 0 | 0 / 0 | 10/10 | 228.4 | 6.0 | 14.4 |
| combined | all of the above in one run | **6/10** | 95/100 | 292.3 | 23.0 | 0 | 0 / 0 | 10/10 | 344.5 | 6.6 | 14.2 |

Failed runs: 6
- uav_failure seed 18: found (missed ['T10'])
- failsafe_failure seed 18: found (missed ['T10'])
- combined seed 12: found (missed ['T7'])
- combined seed 14: found (missed ['T10', 'T7'])
- combined seed 16: found (missed ['T8'])
- combined seed 18: found (missed ['T10'])
