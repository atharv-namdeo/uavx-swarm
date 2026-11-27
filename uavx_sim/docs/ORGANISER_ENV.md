# Organisers' environment: setup and measured numbers

Step 1 of `UBUNTU_TODO.md`, done 24 Nov 2026 on the Legion Pro laptop (Ubuntu 26.04, RTX 5060 Laptop 8 GB,
driver 595.99.02, 32 GB RAM). Organisers' repo `TheAmanAnsari/meity_grand_challenge` at commit `1c84ba1`
(24 Nov 2026, "forest area increased to 1km x 1km"), image `theamanansari/meity-uav-challenge:latest` (18 GB).

## Setup that works on this machine

The host is Ubuntu 26.04, so ROS 2 Humble runs only inside the organisers' Docker image (Ubuntu 22.04).

```bash
# host, once: docker.io + nvidia-container-toolkit (NVIDIA apt repo), user in the docker group
git clone https://github.com/TheAmanAnsari/meity_grand_challenge organiser_sim && cd organiser_sim
docker run -d --name meity_uav_challenge --network host --gpus all \
  -e NVIDIA_DRIVER_CAPABILITIES=all -e LIBGL_ALWAYS_SOFTWARE= \
  -e DISPLAY="$DISPLAY" -e QT_X11_NO_MITSHM=1 -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v "$PWD:/workspace" -w /workspace theamanansari/meity-uav-challenge:latest sleep infinity
docker exec -u 0 meity_uav_challenge bash -c \
  'echo "{\"file_format_version\":\"1.0.0\",\"ICD\":{\"library_path\":\"libEGL_nvidia.so.0\"}}" > /usr/share/glvnd/egl_vendor.d/10_nvidia.json'
docker exec meity_uav_challenge bash .devcontainer/postCreate.sh
docker exec -it meity_uav_challenge bash        # then: source /opt/ros/humble/setup.bash && cd uavsim
```

**GPU rendering must be switched on by hand.** The image sets `LIBGL_ALWAYS_SOFTWARE=1`, and `--gpus all` alone
does not pass the NVIDIA graphics libraries in, so the stock `start_container.sh` renders every camera on the
CPU. Measured with 6 drones: **RTF 0.03** in software, **RTF 0.26** with the three changes above. Worth telling
the organisers, and worth asking which mode the judging machine uses.

## Results

| Check | Result |
|---|---|
| `uavsim plan scenarios/forest_rescue.yaml` | ends with `ready` |
| `uavsim verify` (static) | 6 / 6 pass |
| `uavsim up ... --team ACE`, 6 drones, headless | up; manifest written; run log opened |
| `uavsim verify --live` | all 6 autopilots respond; the 6 "nothing listening on UDP/90x2" lines are false alarms (the ports are bound, but the image has no `ss`) |
| 30 Oct update (targets spawn over time) | already in HEAD; manual §1 "Timing" |
| pymavlink from the host, `udp:127.0.0.1:14650`, `source_system=250` | heartbeat, `LOCAL_POSITION_NED`, `ATTITUDE` all received |
| `uavsim down` | packs `uavsim_runs/ACE_<UTC>.tar.gz` and prints its SHA-256 |

## Numbers from the running sim (6 drones, GPU rendering)

| | Value |
|---|---|
| Real-time factor | 0.26 (30 s wall = 7.7 s sim); CPU about 90 % idle, GPU about 5 % |
| Camera rate | 9.5-9.7 frames per sim-second per drone (nominal 10 Hz), about 2.5 fps wall-clock |
| Camera | 640 × 480, **115° horizontal** FOV (2.0 rad), topic `/<drone>/gimbal_cam/image_raw` |
| Search area | 1000 m × 1000 m forest, x and y from −500 to +500 m, ENU centred on the forest |
| GCS | `pose_enu [-615, 0]`, 24 pads 6 m apart at x = −606; drone *i* spawns at y = −15 + 6*i* (6 drones) |
| Home | the forest centre: drone 0 on its pad reads `LOCAL_POSITION_NED` N −15, E −606; **RTL flies into the forest** |
| MAVLink | drone *i*: sysid *i*+1, `udp:127.0.0.1:14650+10i`, second output 14651+10i |
| Sites | 10 (ids 0-9, ArUco 4x4_50), 2.4 m marker on a 3 m plate, new layout every `up`; some at start, the rest at random times 30 s-30 min, the last at exactly 30 min |
| Trees | up to about 7 m, collision shapes reach 6.5 m; the manual recommends searching at 15-25 m |

## Gaps against our organiser profile (`UAVX_PROFILE=stage2 UAVX_WORLD=organiser`)

The profile in `uavx/config.py` already has the 115° camera, the detection curve, 10 sites arriving until 30 min
and R_COMM 50 / 100 m. It was written for the **previous** layout; the organisers' commit `1c84ba1` (24 Nov) changed it:

| | `UAVX_WORLD=organiser` now | Organisers' sim at `1c84ba1` | To change |
|---|---|---|---|
| Forest | 500 m × 500 m, x and y ±250 | **1000 m × 1000 m, x and y ±500** | `SEARCH_AREA` |
| GCS | x = −365 | **x = −615** (pads at x = −606) | `GCS_POS`, `GEOFENCE` west edge (about −640) |
| GCS to forest edge | 115 m | 115 m (unchanged) | none |
| Farthest point from GCS | about 660 m | **about 1220 m** | battery budget, chain length, transit time |

With R_COMM = 50 m a relay chain from the GCS to the far corner would need about 30 UAVs at 40 m spacing, against 24 pads.
The chain-vs-lanes trade-off and the 20 min battery question (§6 of the TODO) both need re-running before step 2.
`docs/VERSIONS.md` (500 m world, GCS inside it) does not describe the organisers' world either way.
