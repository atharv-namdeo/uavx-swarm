# uavx_sim: the UAV-X Stage 2 swarm

| Folder | Contents |
|---|---|
| `controllers/swarm_supervisor/uavx/` | The swarm: `gcs.py` (ground-station planner), `agent.py` (onboard UAV logic), `comms.py` (multi-hop radio), `sim.py` (simulator), `config.py` (all settings; the organisers' world is `UAVX_WORLD=organiser`) |
| `gazebo/` | Client that flies our swarm on the organisers' ArduPilot drones (`swarm_client.py`), plus dev tools (`cam_test.py`, `fault_drill.py`, `fly_test.py`) |
| `perception/` | ArUco detection, geolocation and the small-marker decoder |
| `tools/` | Benchmarks (`org_categories.py`), evaluation and reports, Jetson scripts (`tools/jetson/`), mission-control page (`tools/showcase/`) |
| `tests/` | 87 tests (`python -m pytest -q tests`) |
| `docs/` | `GAZEBO.md` (how to run in the organisers' sim), `ORGANISER_ENV.md` (their container and the GPU fix), `ORGANISER_CATEGORIES.md`, `PERCEPTION.md`, `ARCHITECTURE.md`, `METRICS.md` and others |
| `results/` | Benchmarks (`bench_20261128_rules/` is the final-rules run), Gazebo runs (`gazebo_runs/`), Jetson results (`jetson/`), recorded Gazebo frames (`gazebo_frames_100/`) |

Settings that matter for judging (all in `config.py`, organiser profile):
- Priority tasks: off (`UAVX_PRIORITY`).
- Shadow search: 300/500 s (`UAVX_SHADOW`, `UAVX_SHADOWMAX`).
- Battery swap: 120 s (`UAVX_SWAP`).
- Standby UAVs: 1 (`UAVX_SPARES`).
- Detection: 10 Hz with 1 m error, measured on the Jetson.
- The Gazebo client runs no scripted faults unless `--faults` is given.

`README_stage1_webots.md` is the Stage 1 (Webots) README, kept for reference.
