# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **10/10** | 100/100 | 250.6 | 23.13 | 0 | 0 / 0 | 10/10 | - | 12.6 | 24.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **10/10** | 100/100 | 316.7 | 24.25 | 0 | 0 / 0 | 10/10 | - | 11.8 | 23.1 |
| double_failure | two hard failures, 400 s and 700 s | **8/10** | 98/100 | 307.1 | 24.25 | 0 | 0 / 0 | 10/10 | - | 11.6 | 21.8 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **10/10** | 100/100 | 264.9 | 23.16 | 0 | 0 / 0 | 10/10 | - | 12.2 | 22.6 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **10/10** | 100/100 | 268.8 | 23.47 | 0 | 0 / 0 | 10/10 | - | 12.9 | 24.2 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **10/10** | 100/100 | 270.1 | 22.93 | 0 | 0 / 0 | 10/10 | - | 12.9 | 23.8 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **10/10** | 100/100 | 273.3 | 24.39 | 0 | 0 / 0 | 10/10 | - | 12.9 | 23.5 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **10/10** | 100/100 | 255.5 | 24.01 | 0 | 0 / 0 | 10/10 | - | 12.7 | 23.6 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **10/10** | 100/100 | 271.6 | 24.18 | 0 | 0 / 0 | 10/10 | - | 12.3 | 24.1 |
| combined | all of the above in one run | **3/10** | 93/100 | 302.3 | 13.57 | 1 | 0 / 0 | 10/10 | - | 10.9 | 18.6 |

Failed runs: 9
- double_failure seed 42: found (missed ['T9'])
- double_failure seed 45: found (missed ['T5'])
- combined seed 41: safe
- combined seed 44: found (missed ['T4'])
- combined seed 45: found (missed ['T5'])
- combined seed 46: found (missed ['T7', 'T9'])
- combined seed 47: found (missed ['T5'])
- combined seed 48: found (missed ['T9'])
- combined seed 49: found (missed ['T9'])
