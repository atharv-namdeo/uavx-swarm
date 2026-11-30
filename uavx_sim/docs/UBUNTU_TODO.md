# What to do on the Ubuntu machine

Deadline: 2 Dec 2026, sent by Azlaan (team lead) to pushpak_gc2026@aero.iitb.ac.in. Everything here has to
run on a Linux host with a GPU (Ubuntu 22.04, ROS 2 Humble, Gazebo Harmonic, ArduPilot Copter SITL).
The Python core in this repo is already validated; what remains is connecting it to the organisers' sim.

## 0. Get the code and check it

```bash
git clone <this repo> && cd uavx_sim_repo/uavx_sim
python3 -m pip install -r requirements.txt            # numpy, Pillow, opencv-contrib-python-headless
python3 -m unittest discover -s tests                  # 105 tests, about 30 s, must say OK
UAVX_PROFILE=stage2 python3 tools/version_stats.py     # the benchmark table in docs/VERSIONS.md
python3 tools/perception_eval.py --occlusion 0         # detector accuracy table in docs/PERCEPTION.md
```

## 1. Organisers' environment (critical path, day 1-2)

**Done 24 Nov 2026**: see `docs/ORGANISER_ENV.md` (setup, GPU fix, measured numbers, gaps against our profile).

1. Follow `docs/PORT_PLAN.md` / the uavsim manual: install, build the plugins, then
   `./bin/uavsim plan scenarios/forest_rescue.yaml` must end with "ready".
2. `./bin/uavsim up scenarios/forest_rescue.yaml --team ACE`; check the manifest with `./bin/uavsim manifest`.
3. Apply the 30 Oct update from `TheAmanAnsari/meity_grand_challenge` (targets spawn over time).
4. Write down the numbers you need from the running sim: GCS pose, pad positions, camera topic, frame rate at
   6 drones (the manual says about 0.3 x real time).

## 2. Connect our code (day 2-5)

1. `swarm_client.py` (new): read `/tmp/uavsim/rescue/manifest.json`; one pymavlink connection per drone
   (`udp:127.0.0.1:14650+10*i`, `source_system=250`); arm, takeoff to 12-30 m above ground, guided waypoints;
   gimbal pitch -90 with `MAV_CMD_DO_MOUNT_CONTROL`; fly back to the spawn pad, never `RTL`.
2. Replace the kinematic `Uav.step()` with MAVLink position setpoints. Keep `SearchStation` (lanes or chain),
   `uavx/control.py` (kill UAV + BER slider) and the link model in `uavx/comms.py`.
3. ROS 2 subscriber on `/<drone>/gimbal_cam/image_raw`; feed `perception.ArucoGeolocator.process(image, pose)`
   with `LOCAL_POSITION_NED` and `ATTITUDE`. Report = marker id + position + time + JPEG evidence (~3 kB).
4. The inter-UAV link is ours to simulate (distance cut-off at R_COMM, loss, bit-error). Keep R_COMM configurable:
   organiser default 50 m, the 100 m case as an explicit override.
5. Do not read ground truth, the world SDF or `ground_truth.json` (fair-play rule 2).

## 3. Perception on the Jetson (day 3-7)

1. JetPack, then record the OpenCV / CUDA / TensorRT versions.
2. Record synchronised frames + telemetry in a ROS 2 bag from the Gazebo run at 15 / 20 / 25 / 30 / 50 m.
3. Replay through: A CPU ArUco, B CUDA-assisted preprocessing, C YOLOv8n TensorRT FP16 (separate benchmark).
4. Measure FPS, mean / median / p95 / p99 latency, recall, id accuracy, geolocation RMSE / p95, CPU/GPU load,
   power, temperature. No predetermined figures: report only what the Jetson measures.
5. Real calibration (intrinsics, distortion) and the horizontal / vertical FOV question to the organisers.

## 4. Radio measurements (teammate, day 1-7)

ESP32S3 distance sweep, echo latency, multi-hop chain (see the earlier plan); fit the loss-vs-distance curve and put
it into `uavx/comms.py` (`loss_prob`) as a calibrated profile.

## 5. Benchmarks and the report (day 7-10)

1. Re-run the strategy comparison in the real sim: lanes vs chain, R_COMM 50 and 100, several seeds, with a UAV
   failure, a radio outage and a BER ramp from the control panel.
2. Fill the PUSHPAK report template (16 sections): results table with mean +- std over seeds, disturbance table,
   architecture diagrams, assumptions list.
3. Demo video: one BASE run and one failure + recovery on the Gazebo build.
4. `./bin/uavsim down` -> `uavsim_runs/ACE_<UTC>.tar.gz`; keep the SHA-256.

## 6. Open questions for the organisers (via Azlaan, at the next session with Prof. Sujit)

- R_COMM and R_SAFE: which values will the judged runs use? Is R_SAFE a minimum separation in flight?
- 30 minute mission against a 20 minute battery: may a UAV land, swap its battery and relaunch?
- Camera intrinsics, and is 115 deg the horizontal FOV?
- Marker id to site category mapping; is ArUco mandatory for scoring?
- Log format for communication metrics; how the Docker image is launched and on what GPU.
- Where is the 10 s clock measured (detection instant and receipt instant)?

## 6a. Organisers' update, 30 Nov (pull the current uavsim and docker repos)

- `test/params.yaml` now has **R_COMM 100**; ours matches. R_COMM is varied during evaluation.
- **Geofence = forest + corridor + GCS apron**: forest x, y -500..500; corridor x -600..-500 (y -500..500);
  apron x -630..-600, y -21..21 (24 pads, 6 m apart, rows at x -606/-612/-618/-624). West of x = -600 only the
  apron is inside. The code models this (`UAVX_FENCE2=1`, `config.FENCE_RECTS`) and places the mule contact
  slots inside it for any R_COMM (`config._fence_slots`); `UAVX_FENCE2=0` restores the old rectangle.
  With R_COMM below 32 m the only slots in reach are on the apron, and the UAV cleared to land then keeps right of
  way only over its own pad (`UAVX_APRONFINAL`, automatic). Results under the new rules: `docs/SWARM_FINAL.md`.
  The apron is a dead end inside the new fence: `UAVX_APRONFIX` (on) prevents the take-off/landing deadlock found on
  30 Nov. In Gazebo, watch the first battery-swap wave: no UAV should hover over the apron for long while another waits.
- Re-check `GCS_POS`, `PADS` and the pad order against a fresh manifest after pulling (`./bin/uavsim manifest`).

## 6b. Before the final Gazebo run (added 29 Nov)

- `python3 uavx_sim/gazebo/fake_sitl_run.py` first: the full client against 8 fake ArduCopters, about a minute.
- Cruise speed is now 12 m/s (`UAVX_SPEED`; the client sets `WPNAV_SPEED` 1200). The camera flyovers in
  `docs/GAZEBO.md` were at 8.5 m/s (39-57 frames per marker pass): repeat one `cam_test.py` flyover at 12 m/s and
  check markers are still decoded (expected ~28-40 frames per pass). If not, run with `UAVX_SPEED=10`.

## 7. Submission checklist (Azlaan sends)

- [ ] Final source code at one commit, with the commit hash written in the report
- [ ] Technical report (PDF, PUSHPAK template)
- [ ] Simulation logs in the organisers' format
- [ ] Reproducibility instructions that regenerate every reported number
- [ ] Demo video link showing a recovery
- [ ] Revised budget resubmitted by Azlaan on the form link; invoices and payment proofs kept
