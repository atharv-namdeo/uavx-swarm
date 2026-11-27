# UAV-X Resilient BVLOS Swarm: Team ACE

PUSHPAK Grand Challenge 2026, GC-1 (Stage 2 submission due 2 Dec 2026).

A search-and-report UAV swarm for the organisers' disaster world: 8 ArduCopter drones (7 searchers
plus 1 standby), a 1 km × 1 km forest, a 50 m radio, R_SAFE 20 m and a 20 min battery. The same
swarm code runs in two places:

- our fast Python simulator, for 110-run benchmarks;
- the organisers' Gazebo + ArduPilot SITL world (`uavx_sim/gazebo/`), with real flight and real cameras.

## Where things stand (27 Nov 2026)

| | Result |
|---|---|
| Organiser test categories, Python sim, 110 runs | **96/110 pass, 1086/1100 sites found, 0 safety violations** (`uavx_sim/docs/ORGANISER_CATEGORIES.md`) |
| Gazebo, 1 drone | take-off, waypoint, landing **0.01 m** from the pad |
| Gazebo, camera | markers detected in **30/30 frames at 15–30 m**, 0.1 m error, 0 false detections (small-marker decoder) |
| Gazebo, 2 drones | marker found and reported, **0.33 m** from truth; both landed on their pads |
| Gazebo, 3-drone fault drill | power-off, outside force-disarm, blackout, priority region: all handled (`uavx_sim/docs/GAZEBO.md`) |
| Gazebo, full 8-drone mission | **not yet completed** (one run was cut off at 772 s by a machine shutdown) |
| Jetson Orin Nano Super | 87 tests pass; ArUco 19 ms per frame (CPU); YOLOv8n TensorRT FP16 17 ms (`uavx_sim/docs/PERCEPTION.md`) |

## Documents

| Document | What it covers |
|---|---|
| `uavx_sim/docs/ORGANISER_CATEGORIES.md` | The 11 disturbance categories, pass rules, results, every design change and the configuration sweep |
| `uavx_sim/docs/GAZEBO.md` | Running the swarm in the organisers' Gazebo sim; flight, camera and fault-drill results |
| `uavx_sim/docs/ORGANISER_ENV.md` | Setting up the organisers' Docker image (and the GPU fix: RTF 0.03 → 0.26) |
| `uavx_sim/docs/PERCEPTION.md` | ArUco detection and geolocation; Jetson measurements |
| `uavx_sim/docs/UBUNTU_TODO.md` | The work plan to submission |
| `uavx_sim/docs/VERSIONS.md`, `ARCHITECTURE.md`, `METRICS.md` | Earlier versions, architecture, metric definitions |

## Quick start (Python simulator, no Gazebo needed)

```bash
cd uavx_sim
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests                     # 87 tests, must say OK
UAVX_JOBS=8 python3 tools/org_categories.py --seeds 10    # the 110-run category benchmark, about 2 min
UAVX_RCOMM=100 python3 tools/org_categories.py --seeds 10 # the 100 m radio case
```

`org_categories.py` sets the organiser profile itself. For your own scripts, set
`UAVX_PROFILE=stage2 UAVX_WORLD=organiser`. Then these environment variables override the defaults:

| Variable | Sets | Default |
|---|---|---|
| `UAVX_N` | fleet size | 8 |
| `UAVX_SPARES` | standby UAVs | 1 |
| `UAVX_RCOMM` | radio range (m) | from `params.yaml` |
| `UAVX_RSAFE` | separation (m) | from `params.yaml` |
| `UAVX_BASEALT` | search altitude (m) | 22 |
| `UAVX_DURATION` | search time (s) | 2500 |
| `UAVX_EARLYSWAP` | early battery-swap window (s) | 250 |
| `UAVX_SHADOW` | silence before the standby shadows a searcher (s) | off |
| `UAVX_SHADOWMAX` | how long a shadow may last (s) | off |
| `UAVX_GOSSIP` | drones share undelivered detections | see `config.py` |
| `UAVX_JOBS` | parallel benchmark workers | |

The judges' parameters (R_SAFE, R_COMM, T_MAX_BATTERY) are read from `uavx_sim/params.yaml`, or
from the file `$UAVX_PARAMS` points to.

## Gazebo (organisers' sim)

See `uavx_sim/docs/GAZEBO.md`. In short:

1. Start their container with this folder mounted at `/ace`, and apply the GPU fix.
2. Inside it, run `uavsim up` with an 8-drone scenario.
3. Run `python3 /ace/gazebo/swarm_client.py`.
4. The operator panel is at http://localhost:8765.

The client uses only the manifest, each drone's own MAVLink telemetry and its camera (fair-play rules).

## Layout

```
uavx_sim/
  controllers/swarm_supervisor/uavx/   swarm core: config, agent (onboard), gcs (planner), comms, sim, metrics, control panel
  perception/                          ArUco geolocator + small-marker decoder
  gazebo/                              swarm_client (Gazebo/ArduPilot), mav (MAVLink drone), fly/cam/fault-drill tools
  tools/                               benchmarks (org_categories, version_stats, perception_eval), jetson/ scripts
  tests/                               87 unit tests
  results/                             benchmark outputs, Gazebo run logs and frames, Jetson logs
  docs/                                everything above
```

## Licence

MIT for our code. Webots (Apache-2.0); the Ultralytics YOLOv8n weights in `uavx_sim/models/` are AGPL-3.0.
