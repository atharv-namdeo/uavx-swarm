# Organiser test categories (R_COMM 100 m, R_SAFE 20 m, 8 UAVs, lanes, 10 seeds)

| Category | Disturbance | Pass | Found | Spawn->GCS (s) | Min sep (m) | Unsafe eps | Geofence / depleted | Landed | Priority resp. (s) | Connectivity % | HB PDR % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | no disturbance | **0/10** | 100/100 | 265.2 | 22.97 | 0 | 9607 / 0 | 10/10 | - | 12.8 | 24.2 |
| uav_failure | hard failure (motors + radio) of a searcher at 400 s | **0/10** | 99/100 | 275.5 | 27.95 | 0 | 8261 / 0 | 10/10 | - | 12.3 | 22.9 |
| double_failure | two hard failures, 400 s and 700 s | **0/10** | 100/100 | 296.3 | 20.23 | 0 | 6624 / 0 | 10/10 | - | 11.4 | 22.0 |
| failsafe_failure | failure with the radio still up (EMERGENCY heard) at 500 s | **0/10** | 100/100 | 309.5 | 24.39 | 0 | 8185 / 0 | 10/10 | - | 12.2 | 23.1 |
| uav_radio_outage | one UAV's radio down for 120 s at 600 s | **0/10** | 100/100 | 261.1 | 26.39 | 0 | 16411 / 0 | 10/10 | - | 13.1 | 24.3 |
| swarm_blackout | every UAV radio down for 120 s at 600 s | **0/10** | 100/100 | 266.1 | 22.89 | 0 | 25569 / 0 | 10/10 | - | 12.9 | 23.9 |
| gcs_blackout | GCS radio down for 180 s at 600 s | **0/10** | 100/100 | 277.9 | 29.5 | 0 | 49703 / 0 | 10/10 | - | 12.9 | 23.4 |
| packet_loss | 30% extra loss on every link 300-1500 s, 70% for 120 s at 900 s | **0/10** | 100/100 | 262.2 | 25.59 | 0 | 10190 / 0 | 10/10 | - | 12.8 | 23.8 |
| battery_fault | a UAV loses 40% charge at once at 600 s | **0/10** | 100/100 | 268.5 | 29.5 | 0 | 8210 / 0 | 10/10 | - | 11.7 | 23.7 |
| combined | all of the above in one run | **0/10** | 98/100 | 306.9 | 23.04 | 0 | 59586 / 0 | 10/10 | - | 11.1 | 18.4 |

Failed runs: 100
- baseline seed 0: safe
- baseline seed 1: safe
- baseline seed 2: safe
- baseline seed 3: safe
- baseline seed 4: safe
- baseline seed 5: safe
- baseline seed 6: safe
- baseline seed 7: safe
- baseline seed 8: safe
- baseline seed 9: safe
- uav_failure seed 0: safe
- uav_failure seed 1: safe
- uav_failure seed 2: safe
- uav_failure seed 3: safe
- uav_failure seed 4: safe, found (missed ['T8'])
- uav_failure seed 5: safe
- uav_failure seed 6: safe
- uav_failure seed 7: safe
- uav_failure seed 8: safe
- uav_failure seed 9: safe
- double_failure seed 0: safe
- double_failure seed 1: safe
- double_failure seed 2: safe
- double_failure seed 3: safe
- double_failure seed 4: safe
- double_failure seed 5: safe
- double_failure seed 6: safe
- double_failure seed 7: safe
- double_failure seed 8: safe
- double_failure seed 9: safe
- failsafe_failure seed 0: safe
- failsafe_failure seed 1: safe
- failsafe_failure seed 2: safe
- failsafe_failure seed 3: safe
- failsafe_failure seed 4: safe
- failsafe_failure seed 5: safe
- failsafe_failure seed 6: safe
- failsafe_failure seed 7: safe
- failsafe_failure seed 8: safe
- failsafe_failure seed 9: safe
- uav_radio_outage seed 0: safe
- uav_radio_outage seed 1: safe
- uav_radio_outage seed 2: safe
- uav_radio_outage seed 3: safe
- uav_radio_outage seed 4: safe
- uav_radio_outage seed 5: safe
- uav_radio_outage seed 6: safe
- uav_radio_outage seed 7: safe
- uav_radio_outage seed 8: safe
- uav_radio_outage seed 9: safe
- swarm_blackout seed 0: safe
- swarm_blackout seed 1: safe
- swarm_blackout seed 2: safe
- swarm_blackout seed 3: safe
- swarm_blackout seed 4: safe
- swarm_blackout seed 5: safe
- swarm_blackout seed 6: safe
- swarm_blackout seed 7: safe
- swarm_blackout seed 8: safe
- swarm_blackout seed 9: safe
- gcs_blackout seed 0: safe
- gcs_blackout seed 1: safe
- gcs_blackout seed 2: safe
- gcs_blackout seed 3: safe
- gcs_blackout seed 4: safe
- gcs_blackout seed 5: safe
- gcs_blackout seed 6: safe
- gcs_blackout seed 7: safe
- gcs_blackout seed 8: safe
- gcs_blackout seed 9: safe
- packet_loss seed 0: safe
- packet_loss seed 1: safe
- packet_loss seed 2: safe
- packet_loss seed 3: safe
- packet_loss seed 4: safe
- packet_loss seed 5: safe
- packet_loss seed 6: safe
- packet_loss seed 7: safe
- packet_loss seed 8: safe
- packet_loss seed 9: safe
- battery_fault seed 0: safe
- battery_fault seed 1: safe
- battery_fault seed 2: safe
- battery_fault seed 3: safe
- battery_fault seed 4: safe
- battery_fault seed 5: safe
- battery_fault seed 6: safe
- battery_fault seed 7: safe
- battery_fault seed 8: safe
- battery_fault seed 9: safe
- combined seed 0: safe
- combined seed 1: safe
- combined seed 2: safe
- combined seed 3: safe
- combined seed 4: safe
- combined seed 5: safe, found (missed ['T10'])
- combined seed 6: safe
- combined seed 7: safe
- combined seed 8: safe
- combined seed 9: safe, found (missed ['T8'])
