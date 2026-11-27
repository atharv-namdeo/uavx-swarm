# UAV-X versions and benchmarks

Means over 5 seeds, Stage 2 rules (500 m x 500 m area, 100 m radio, 10 m/s),
with a scripted UAV failure, a radio outage and a battery fault.
Regenerate with `python tools/version_stats.py`.

| | Amith's Stage 2 | Azlaan's Stage 2, lanes (GCS south) | Azlaan's Stage 2, chain (GCS south) | Azlaan's Stage 2, chain (GCS centre) |
|---|---|---|---|---|
| Strategy / UAVs | lanes / 5 | lanes / 6 | wiper chain / 6 | wiper chain / 6 |
| Targets found (of 8) | 8.0 | 8.0 | 8.0 | 8.0 |
| Reports within 10 s (of 8) | 2.0 | 3.0 | 8.0 | 8.0 |
| Avg spawn to detect (s) | 95.2 (max 265.0) | 35.7 (max 84.0) | 132.6 (max 303.1) | 120.5 (max 315.5) |
| Avg detect to GCS (s) | 20.6 (max 35.6) | 17.2 (max 35.9) | 0.7 (max 4.8) | 0.7 (max 5.2) |
| Avg spawn to GCS (s) | 115.9 | 52.9 | 133.4 | 121.3 |
| Area covered (%) | 96.2 | 100.0 | 99.4 | 99.9 |
| Connectivity (%) | 17.2 | 16.7 | 92.9 | 95.7 |
| Heartbeat delivery (%) | 21.7 | 21.2 | 94.0 | 96.3 |
| Min separation (m) | 5.0 | 6.0 | 5.01 | 5.77 |
| Near misses / collisions | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Internal constraints met (of 5) | 0 | 0 | 5 | 5 |

The default (`UAVX_SEARCH=auto`) picks the chain whenever it can reach every
corner; `UAVX_SEARCH=lanes` forces the faster-finding but late-reporting lanes.

Assumptions still to confirm with the organisers: GCS position, ArUco marker
size, camera model, detection probability and radio loss law.
