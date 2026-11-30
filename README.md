# UAV-X Resilient BVLOS Swarm: Team ACE

PUSHPAK Grand Challenge 2026, GC-1 (Stage 2 submission due 2 Dec 2026).

A search-and-report UAV swarm for the organisers' disaster world: 8 ArduCopter drones (7 searchers
plus 1 standby), a 1 km × 1 km forest, a 100 m radio (organisers, 30 Nov; the judges will vary it), R_SAFE 20 m
and a 20 min battery. The same
swarm code runs in two places:

- our fast Python simulator, for 110-run benchmarks;
- the organisers' Gazebo + ArduPilot SITL world (`uavx_sim/gazebo/`), with real flight and real cameras.

## Where things stand (30 Nov 2026)

`main` = the merged version: the team's final-submission rules (organisers' 28 Nov answers: no priority tasks,
120 s battery swap, Jetson-measured detector, 10 s rule from send) plus our swarm fixes, cruise 12 m/s. Full numbers, every fix,
every rejected idea and the known limits: **`uavx_sim/docs/SWARM_FINAL.md`**.

**Organisers' 30 Nov update** (R_COMM 100; geofence = forest + 100 m corridor + GCS apron, nothing else west of
x = −600): the fence is modelled as that union, and the mule contact slots are now computed from R_COMM, R_SAFE, the pads
and the fence (both teams' old slots were outside the new fence). Re-validated under the new rules, current defaults:

<!-- nov30-table -->
| Condition | Pass | Sites | Site→GCS | Unsafe | Closest | Fence / depleted |
|---|---|---|---|---|---|---|
| R_COMM 100 (organisers' default), seeds 0–19 | 198/200 | 1998/2000 | 202 s | 0 | 23.0 m | 0 / 0 |
| R_COMM 100, seeds 20–39 | 198/200 | 1997/2000 | 195 s | 0 | 22.0 m | 0 / 0 |
| R_COMM 100, fresh seeds 40–79 | pending | | | | | |
| R_COMM 50, seeds 0–19 | 196/200 | 1995/2000 | 207 s | 0 | 22.4 m | 0 / 0 |
| R_COMM 50, seeds 20–39 | 195/200 | 1994/2000 | 202 s | 0 | 22.0 m | 0 / 0 |
| R_COMM 30 (before the apron rule) | 94/100 | 995/1000 | 235 s | 1 | 17.3 m | 0 / 0 |
| R_COMM 30, apron rule | pending | | | | | |
| R_COMM 30, apron rule, seeds 50–59 | pending | | | | | |
| R_COMM 30, no apron rule, seeds 50–59 | pending | | | | | |
| R_COMM 35 | pending | | | | | |
| R_COMM 40 | 99/100 | 999/1000 | 216 s | 0 | 22.1 m | 0 / 0 |
| R_COMM 50 | 99/100 | 999/1000 | 212 s | 0 | 22.8 m | 0 / 0 |
| R_COMM 150 | 99/100 | 999/1000 | 195 s | 0 | 23.2 m | 0 / 0 |
| R_SAFE 30 | 99/100 | 999/1000 | 201 s | 0 | 31.5 m | 0 / 0 |
| T_MAX_BATTERY 15 min | 99/100 | 999/1000 | 210 s | 0 | 22.8 m | 0 / 0 |
| T_MAX_BATTERY 30 min | 100/100 | 1000/1000 | 207 s | 0 | 24.0 m | 0 / 0 |
<!-- /nov30-table -->

The comparison below was run under the 28 Nov rules (R_COMM 50, old fence), same code otherwise.

| Test (Python sim, organiser world, 10 trouble categories) | Final-submission version | **This version** |
|---|---|---|
| 40 worlds × 10 categories (400 runs), passing every check | 369 | **392** |
| 40 brand-new worlds, never used for tuning (400 runs) | 366 | **395** |
| params.yaml changed (R_COMM 30/40/100, R_SAFE 30, battery 15/30 min; 100 runs each) | 48–96 | **97–100**, 0 unsafe |
| Robustness sweep, 400 random params.yaml values, R_COMM ≥ 30 m | | 0 crashes, 0 safety violations, 349/360 pass |
| Site appears → report at the GCS (mean) | ~303 s | **~207 s** |
| Closest approach between two UAVs (R_SAFE 20 m) | ~10 m | **22.8 m**, 0 safety violations |

| Other | Result |
|---|---|
| Gazebo bridge without Gazebo (`gazebo/fake_sitl_run.py`) | full client flies 8 fake ArduCopters: launch, search, hard failure, GCS blackout, all landed |
| Gazebo, 1–3 drones (25–27 Nov) | flight, camera detection (30/30 frames, 0.1 m error), fault drill (`uavx_sim/docs/GAZEBO.md`) |
| Gazebo, full 8-drone mission | **not yet completed** in the real sim |
| Jetson Orin Nano Super | ArUco 19 ms per frame (CPU); YOLOv8n TensorRT FP16 17 ms (`uavx_sim/docs/PERCEPTION.md`) |
| Unit tests | 105 pass (18 added 29-30 Nov: strip merge, radio-down, vertical safety, keep-landing, fair play, fence slots, apron deadlock) |

## Documents

| Document | What it covers |
|---|---|
| `uavx_sim/docs/SWARM_FINAL.md` | **Start here.** Final configuration vs the final-submission version: results, fixes, rejected ideas, stress tests, known limits |
| `uavx_sim/docs/GAZEBO.md` | Running the swarm in the organisers' Gazebo sim; flight, camera and fault-drill results |
| `uavx_sim/docs/ORGANISER_ENV.md` | Setting up the organisers' Docker image (and the GPU fix: RTF 0.03 → 0.26) |
| `uavx_sim/docs/PERCEPTION.md` | ArUco detection and geolocation; Jetson measurements |
| `uavx_sim/docs/UBUNTU_TODO.md` | The work plan to submission, open organiser questions, submission checklist |
| `uavx_sim/docs/ORGANISER_CATEGORIES.md`, `SWARM_RESULTS_28NOV.md` | Earlier category results and design history |
| `uavx_sim/docs/VERSIONS.md`, `ARCHITECTURE.md`, `METRICS.md` | Earlier versions, architecture, metric definitions |

## Quick start (Python simulator, no Gazebo needed)

```bash
cd uavx_sim
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests                         # 105 tests, must say OK
UAVX_JOBS=8 python3 tools/org_categories.py --seeds 20        # 200-run category benchmark (seeds 0-19)
python3 tools/org_categories.py --seeds 20 --seed0 20 --tag holdout
python3 tools/targets.py results/org_categories.json results/org_categories_holdout.json
UAVX_RCOMM=30 python3 tools/org_categories.py --seeds 10 --seed0 40 --tag rc30   # a stress condition
python3 tools/fuzz_params.py --cases 100 --jobs 4             # robustness sweep: random params.yaml values
python3 gazebo/fake_sitl_run.py --duration 300 --rate 10      # the Gazebo client against fake ArduCopters
```

`org_categories.py` sets the organiser profile itself. For your own scripts, set
`UAVX_PROFILE=stage2 UAVX_WORLD=organiser`. The judges' parameters (R_SAFE, R_COMM, T_MAX_BATTERY) are read from
`uavx_sim/params.yaml`, or from the file `$UAVX_PARAMS` points to; `UAVX_RCOMM` / `UAVX_RSAFE` override them.

Every behaviour has a switch (environment variable), so any fix can be turned off and the same seeds re-run.
Current defaults (organiser profile, `config.py`):

| Variable | What it does | Default |
|---|---|---|
| `UAVX_N`, `UAVX_SPARES` | fleet size, standby UAVs | 8, 1 |
| `UAVX_BASEALT` | search altitude (m): 2 passes per strip | 25 |
| `UAVX_SPEED` | cruise speed (m/s); the Gazebo client sets `WPNAV_SPEED` from it | 12 |
| `UAVX_DURATION` | search time (s) | 2500 |
| `UAVX_SWAP` | battery swap time on the pad (s) | 120 |
| `UAVX_PRIORITY` | priority tasks (organisers: none) | 0 |
| `UAVX_ABORT` | lost-link return after this much silence (s) | 900 |
| `UAVX_MULEFIX`, `UAVX_MULEADAPT` | delivery slots in radio range, computed from R_COMM, R_SAFE, the pads and the fence | 1, 1 |
| `UAVX_FENCE2` | geofence = forest + corridor + GCS apron (organisers, 30 Nov); 0 = the old single rectangle | 1 |
| `UAVX_APRONFIX` | new fence: a lander stalled next to a UAV pinned on the apron loses its clearance for 30 s (2 = also hold the apron after take-off; measured, not used) | 1 |
| `UAVX_APRONFINAL` | when the slots must sit on the apron (R_COMM < 32 m), the UAV cleared to land keeps right of way only over its own pad | 1 (auto) |
| `UAVX_EARLYSWAP` | whole-fleet early battery swap | 0 (off) |
| `UAVX_RELIEF`, `UAVX_CIRC` | standby takes a strip over in the air; sweeps against the owner's direction | 1, 1 |
| `UAVX_SHADOW`, `UAVX_SHADOWMAX` | standby shadows a searcher silent this long (s), for at most (s) | 300, 500 |
| `UAVX_SPANPUSH` | a merged span goes into the neighbour's next command at once | 1 |
| `UAVX_IFLOST` | searchers are told in advance which overdue neighbour's strips to take, and when | 2 |
| `UAVX_EMSEP` | R_SAFE kept around a failsafe descent, from above too | 1 |
| `UAVX_KEEPLAND` | near a failsafe descent above: finish landing / hold, never climb toward it; apron owner yields | 1 |
| `UAVX_DEAF` | GCS radio-down time does not count toward presuming a UAV lost | 1 |
| `UAVX_AVOIDGUARD`, `UAVX_VSEP` | safety nets: no push or climb/descent toward a UAV already inside R_SAFE + 1.5 m | 2, 1 |
| `UAVX_GOSSIP` | UAVs in reach swap undelivered detections | 1 |
| `UAVX_RESUME`, `UAVX_METALIVE`, `UAVX_CREDIT`, `UAVX_SPANGOSSIP`, `UAVX_MULEDEFER`, `UAVX_LINGER` | tried and rejected (see `SWARM_FINAL.md`) | off |
| `UAVX_JOBS` | parallel benchmark workers | CPUs − 1 |

## Gazebo (organisers' sim)

See `uavx_sim/docs/GAZEBO.md`. In short:

1. Start their container with this folder mounted at `/ace`, and apply the GPU fix.
2. Inside it, run `uavsim up` with an 8-drone scenario.
3. Run `python3 /ace/gazebo/swarm_client.py`.
4. The operator panel is at http://localhost:8765.

The client uses only the manifest, each drone's own MAVLink telemetry and its camera (fair-play rules).
It runs no scripted faults unless `--faults` or `--script` is given (the organisers inject their own).

Before a long Gazebo session, `python3 uavx_sim/gazebo/fake_sitl_run.py` runs the same client against eight fake
ArduCopters in about a minute (no Gazebo, no ArduPilot). It caught a start-up crash on 29 Nov: the client's import
path let `controllers/swarm_supervisor/perception.py` hide the `perception/` package (fixed).

## Layout

```
uavx_sim/
  controllers/swarm_supervisor/uavx/   swarm core: config, agent (onboard), gcs (planner), comms, sim, metrics, control panel
  perception/                          ArUco geolocator + small-marker decoder
  gazebo/                              swarm_client (Gazebo/ArduPilot), mav (MAVLink drone), fly/cam/fault-drill tools,
                                       fake_sitl_run.py + fake_sitl/ (no-Gazebo smoke test of the client)
  tools/                               benchmarks (org_categories, targets, fuzz_params, version_stats, perception_eval), jetson/ scripts
  tests/                               105 unit tests
  results/                             benchmark outputs, Gazebo run logs and frames, Jetson logs
  docs/                                everything above
```

## Licence

MIT for our code. Webots (Apache-2.0); the Ultralytics YOLOv8n weights in `uavx_sim/models/` are AGPL-3.0.
