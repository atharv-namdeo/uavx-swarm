# Organiser test categories (R_COMM 30 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **7/10** | 97/100 | 675.7 | 20.64 | 0 | 0 / 0 | 10/10 | - | 6.5 | 22.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **4/10** | 91/100 | 818.5 | 18.29 | 1 | 0 / 0 | 8/10 | - | 6.0 | 19.1 |
| double_failure | two hard failures, 400 s and 700 s | **1/10** | 87/100 | 874.2 | 18.88 | 1 | 0 / 0 | 9/10 | - | 5.5 | 21.7 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **4/10** | 96/100 | 807.3 | 18.29 | 1 | 0 / 0 | 9/10 | - | 6.1 | 20.2 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **8/10** | 98/100 | 680.8 | 20.64 | 0 | 0 / 0 | 10/10 | - | 6.5 | 22.1 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **5/10** | 94/100 | 671.1 | 19.33 | 1 | 0 / 0 | 10/10 | - | 6.7 | 22.1 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **8/10** | 98/100 | 684.6 | 19.92 | 1 | 0 / 0 | 9/10 | - | 6.6 | 21.8 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **5/10** | 89/100 | 682.7 | 18.88 | 1 | 0 / 0 | 9/10 | - | 6.0 | 20.9 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **6/10** | 91/100 | 638.7 | 21.52 | 0 | 0 / 0 | 10/10 | - | 5.9 | 23.0 |
| combined | all of the above in one run | **0/10** | 77/100 | 832.7 | 18.46 | 0 | 0 / 0 | 9/10 | - | 5.4 | 16.9 |

Failed runs: 52
- baseline seed 40: found (missed ['T6'])
- baseline seed 46: found (missed ['T9'])
- baseline seed 47: found (missed ['T9'])
- uav_failure seed 40: landed, found (missed ['T10', 'T4', 'T6'])
- uav_failure seed 41: landed, found (missed ['T1', 'T7'])
- uav_failure seed 46: found (missed ['T9'])
- uav_failure seed 47: found (missed ['T9'])
- uav_failure seed 48: safe
- uav_failure seed 49: found (missed ['T10', 'T7'])
- double_failure seed 40: found (missed ['T10', 'T4', 'T6'])
- double_failure seed 41: found (missed ['T1', 'T4', 'T7'])
- double_failure seed 42: found (missed ['T10', 'T9'])
- double_failure seed 43: found (missed ['T9'])
- double_failure seed 44: landed
- double_failure seed 45: found (missed ['T10'])
- double_failure seed 46: found (missed ['T10', 'T9'])
- double_failure seed 47: found (missed ['T9'])
- double_failure seed 48: safe
- failsafe_failure seed 43: found (missed ['T9'])
- failsafe_failure seed 44: landed
- failsafe_failure seed 46: found (missed ['T9'])
- failsafe_failure seed 47: found (missed ['T9'])
- failsafe_failure seed 48: safe
- failsafe_failure seed 49: found (missed ['T10'])
- uav_radio_outage seed 40: found (missed ['T6'])
- uav_radio_outage seed 47: found (missed ['T9'])
- swarm_blackout seed 40: found (missed ['T10', 'T4', 'T8'])
- swarm_blackout seed 42: safe
- swarm_blackout seed 46: found (missed ['T9'])
- swarm_blackout seed 47: found (missed ['T9'])
- swarm_blackout seed 49: found (missed ['T7'])
- gcs_blackout seed 40: safe, found (missed ['T4'])
- gcs_blackout seed 47: landed, found (missed ['T9'])
- packet_loss seed 40: landed, found (missed ['T4', 'T6'])
- packet_loss seed 43: found (missed ['T9'])
- packet_loss seed 46: found (missed ['T10', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9'])
- packet_loss seed 47: found (missed ['T9'])
- packet_loss seed 48: safe
- battery_fault seed 40: found (missed ['T4', 'T8'])
- battery_fault seed 43: found (missed ['T10', 'T2', 'T6', 'T9'])
- battery_fault seed 46: found (missed ['T7', 'T9'])
- battery_fault seed 49: found (missed ['T7'])
- combined seed 40: found (missed ['T4', 'T6', 'T8'])
- combined seed 41: found (missed ['T1', 'T10', 'T3'])
- combined seed 42: found (missed ['T10'])
- combined seed 43: found (missed ['T10', 'T2', 'T9'])
- combined seed 44: found (missed ['T10', 'T4', 'T6'])
- combined seed 45: found (missed ['T2', 'T7'])
- combined seed 46: landed, found (missed ['T1', 'T10', 'T4', 'T7'])
- combined seed 47: found (missed ['T9'])
- combined seed 48: found (missed ['T10'])
- combined seed 49: found (missed ['T10', 'T7'])
