# UAV-X Stage 2 — organiser run guide

Team ACE · ACE Robotics, VIT Vellore  
PUSHPAK / UAV-X Stage 2 · final code: github.com/atharv-namdeo/uavx-swarm, branch main

The Stage 2 entry is in `uavx-swarm/uavx_sim` (the `source/` folder of the submission zip is the same code); the organisers' simulator is a separate checkout. This follows the organisers' sample-repository handoff style: folder placement, prerequisites, setup and launch commands.

## 1. Put both repositories side by side

On a Linux host with Docker installed (NVIDIA Container Toolkit recommended for GPU rendering):

```bash
mkdir -p ~/uavx-submission && cd ~/uavx-submission
git clone https://github.com/TheAmanAnsari/meity_grand_challenge.git organiser_sim
git clone https://github.com/atharv-namdeo/uavx-swarm.git
```

Expected layout:

```text
~/uavx-submission/
├── organiser_sim/
└── uavx-swarm/
    └── uavx_sim/
```

## 2. Start the organiser container — command 1

```bash
cd ~/uavx-submission/organiser_sim
docker run -d --name meity_uav_challenge --network host --gpus all \
  -e NVIDIA_DRIVER_CAPABILITIES=all -e LIBGL_ALWAYS_SOFTWARE= \
  -e DISPLAY="$DISPLAY" -e QT_X11_NO_MITSHM=1 \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v "$PWD:/workspace" \
  -v "$HOME/uavx-submission/uavx-swarm/uavx_sim:/ace" \
  -w /workspace theamanansari/meity-uav-challenge:latest sleep infinity
```

This mounts the organiser simulator at `/workspace` and Team ACE's Stage 2 code at `/ace`.

## 3. Prepare the eight-UAV scenario — command 2

Run the image setup once per new container, then open its shell:

```bash
docker exec meity_uav_challenge bash .devcontainer/postCreate.sh
docker exec -it meity_uav_challenge bash
```

Inside the container:

```bash
source /opt/ros/humble/setup.bash
cd /workspace/uavsim
sed -e 's/count: 4/count: 8/' -e 's/headless: false/headless: true/' \
  scenarios/forest_rescue.yaml > /tmp/ace8.yaml
./bin/uavsim up /tmp/ace8.yaml --team ACE
```

Confirm that `/tmp/uavsim/rescue/manifest.json` exists and lists eight vehicles.

## 4. Launch Team ACE — command 3

Still inside the container:

```bash
cd /ace
./run_ace_swarm.sh
```

The launcher validates the eight-vehicle manifest, sources ROS 2 Humble, selects `UAVX_PROFILE=stage2` and `UAVX_WORLD=organiser`, and sets shadow search to 300 s / 500 s maximum. Scripted development faults are disabled unless `--faults` is explicitly passed. Do not pass it during a scored mission.

The Gazebo operator panel is at <http://localhost:8765>.

## 5. Stop and pack the organiser run

After the controller exits, from the same container shell:

```bash
cd /workspace/uavsim
./bin/uavsim down /tmp/ace8.yaml
```

Keep the generated organiser run archive and printed SHA-256 checksum. Do not stop Docker before packing completes.

## Optional mission-control showcase

From a host shell:

```bash
cd ~/uavx-submission/uavx-swarm/uavx_sim
python3 tools/showcase/server.py --jetson none --port 8090
```

Open <http://localhost:8090>. Replace `--jetson none` with the actual SSH target only when the Jetson is connected and reachable. This showcase is separate from the disturbance panel at port 8765.

## Safety status — read before judging

Two 8-UAV runs of the final code in the organisers' Gazebo (2 Dec, 300 s search each, no injected faults; logs in
`results/gazebo_runs/20261202T104347Z/` and `20261202T131519Z/`, report Table 10.2):

- **G1** (commit ed17be8): three approaches below R_SAFE (closest 9.05 m) while one UAV flew out across three
  searchers' strips. Cause: the planner assumed a UAV stops at once, while ArduPilot needs 20-30 m to brake.
- **G2** (commit fe5cde1, with the braking-distance limit, report section 8): closest pair 28.65 m, no approach below
  R_SAFE, 0 collisions, 0 geofence violations, 0 battery depletions, lowest airborne battery 50.3 %. The audit below
  passes every check except "surviving fleet landed": the client's time limit (search + 400 s) ended this short run
  with two UAVs still flying home.

After a run, check it with the [Gazebo safety audit](../tools/audit_gazebo_safety.py) against its `results.json`
(`python3 tools/audit_gazebo_safety.py results/gazebo_runs/<UTC>/results.json`). It checks the current `R_SAFE`, the
team's 10 % landing reserve, collision, geofence and depletion, site completion and surviving-fleet landing.

For panel meanings, see [Operator control guide](OPERATOR_GUIDE.md). For technical details and test history, see
[GAZEBO.md](GAZEBO.md) and the technical report (`docs/report/`).
