# uavx_sim: the UAV-X Stage 2 swarm

| Folder | Contents |
|---|---|
| `controllers/swarm_supervisor/uavx/` | The swarm: `gcs.py` (ground-station planner), `agent.py` (onboard UAV logic), `comms.py` (multi-hop radio), `sim.py` (simulator), `config.py` (all settings; the organisers' world is `UAVX_WORLD=organiser`) |
| `gazebo/` | Client that flies our swarm on the organisers' ArduPilot drones (`swarm_client.py`), plus dev tools (`cam_test.py`, `fault_drill.py`, `fly_test.py`) and `fake_sitl_run.py` (client smoke test without Gazebo) |
| `perception/` | ArUco detection, geolocation and the small-marker decoder |
| `tools/` | Benchmarks (`org_categories.py`, `targets.py`), robustness sweep (`fuzz_params.py`), evaluation and reports, Jetson scripts (`tools/jetson/`), mission-control page (`tools/showcase/`) |
| `tests/` | 105 tests (`python -m pytest -q tests`) |
| `docs/` | `ORGANISER_RUN.md` (evaluators: three commands to run our swarm in the organisers' container), `OPERATOR_GUIDE.md` (the operator panel at port 8765 where evaluators inject disturbances: UAV power or radio off, BER slider, swarm and GCS blackouts, restore), `GAZEBO.md` (how to run in the organisers' sim), `ORGANISER_ENV.md` (their container and the GPU fix), `ORGANISER_CATEGORIES.md`, `PERCEPTION.md`, `ARCHITECTURE.md`, `METRICS.md` and others |
| `results/` | Benchmarks (`bench_20261128_rules/` is the final-rules run), Gazebo runs (`gazebo_runs/`), Jetson results (`jetson/`), recorded Gazebo frames (`gazebo_frames_100/`) |

Settings that matter for judging (all in `config.py`, organiser profile; full list in the top-level README):
- Priority tasks: off (`UAVX_PRIORITY`).
- Shadow search: 300/500 s (`UAVX_SHADOW`, `UAVX_SHADOWMAX`); if-lost briefing on (`UAVX_IFLOST=2`).
- Battery swap: 120 s (`UAVX_SWAP`). Standby UAVs: 1 (`UAVX_SPARES`).
- Separation: R_SAFE from params.yaml, kept around failsafe descents too (`UAVX_EMSEP`), with safety nets
  (`UAVX_AVOIDGUARD=2`, `UAVX_VSEP=1`).
- Detection: 10 Hz with 1 m error, measured on the Jetson.
- The Gazebo client runs no scripted faults unless `--faults` is given.
- Results and the reasons for every setting: `docs/SWARM_FINAL.md`.

`README_stage1_webots.md` is the Stage 1 (Webots) README, kept for reference.
