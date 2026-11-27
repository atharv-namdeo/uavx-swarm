# Porting to the organisers' environment (uavsim)

Source: `NirmanJaiswal36/uavsim` manual and `TheAmanAnsari/meity_grand_challenge`.
Status: **not run yet**. The development PC has no Docker, no WSL distribution, integrated graphics
and 15.6 GB RAM; the stack is Ubuntu 22.04 + ROS 2 Humble + Gazebo Harmonic + ArduPilot SITL and runs
at about 0.3 x real time even on a workstation. It must be done on a Linux machine (Azlaan's Jetson
host, a workstation, or a cloud GPU VM).

## What the real environment is (manual)

| Item | Value |
|---|---|
| Area | 500 x 500 m forest, x and y -250..250, 726 trees (canopy 5 m oak, 1.6 m pine); cruise >= 10 m above ground |
| GCS | x = -365 m, west of the forest; 24 pads 6 m apart; ArduPilot home is the forest centre (RTL flies into the forest: land on the spawn pad instead) |
| Drone | `ardupilot_iris_gimbal`, 3-axis gimbal camera, 640 x 480, HFOV 2.0 rad, 10 Hz nominal, `/<drone>/gimbal_cam/image_raw` |
| Down-looking | `MAV_CMD_DO_MOUNT_CONTROL` pitch -90 |
| MAVLink | pymavlink on `udp:127.0.0.1:14650 + 10*i`, `source_system=250`; endpoints are in `/tmp/uavsim/rescue/manifest.json` |
| Targets | 10 sites, ArUco 4x4_50 ids 0-9, 3 m plate / 2.4 m marker; a few at start, the rest at random times 30 s - 30 min, the last at exactly 30 min; new random layout every run |
| Rules | only camera images, own telemetry and the manifest; no ground truth, no world edits |
| Hand-in | `uavsim down` packs `uavsim_runs/<team>_<UTC>.tar.gz` (pose bag + run_info); the final run is on their machine with an unseen layout |

The manual does not give: `R_COMM`, `R_SAFE`, battery parameters (your yaml says 50 m, 20 m, 20 min), a
camera intrinsic matrix, or the log format for communication. These must come from the organisers.

## What changes in our design

1. **Everything reads the camera and telemetry**, not simulator truth. `perception/geo.py` is the detector;
   the `_detect` model in the Python sim is only a stand-in until it is replaced by it.
2. **The 10 s report needs a real transport.** There is no simulated mesh in uavsim: the swarm has to
   implement its own inter-UAV link model (distance cut-off at `R_COMM`, loss, BER) on top of MAVLink/ROS,
   and log it in whatever format the organisers specify.
3. **The GCS is 130 m outside the area.** A relay chain from the GCS spends its first ranks on the approach.
4. **Mission length is 30+ minutes** against a 20 minute battery: battery swaps (or an answer from the
   organisers) are needed.

## Port steps

1. Linux host: install per the manual (or the Docker image), `./bin/uavsim plan scenarios/forest_rescue.yaml`, `up`.
2. `swarm_client.py`: read the manifest, one pymavlink connection per drone, arm / takeoff / guided waypoints,
   gimbal to -90 deg, ROS 2 subscriber for the image topic.
3. Replace the kinematic `Uav.step` with MAVLink position setpoints; keep the planner (`SearchStation`, lanes
   or chain), the control panel and the link model.
4. Feed frames to `perception.ArucoGeolocator` with telemetry from `LOCAL_POSITION_NED` + `ATTITUDE`.
5. Record frames + telemetry in a ROS 2 bag for the replay benchmark (CPU vs CUDA vs TensorRT on the Jetson).
6. Re-run `tools/org_bench.py` equivalents against the real sim and compare with the Python numbers.
