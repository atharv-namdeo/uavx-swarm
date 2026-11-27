# Running the UAV-X swarm in the organisers' Gazebo sim (27 Nov 2026)

`gazebo/swarm_client.py` flies our swarm in the organisers' `uavsim`: Gazebo Harmonic +
ArduPilot SITL, commit `1c84ba1`, 1 km × 1 km forest.

The client runs the same planner, onboard logic, separation and apron rules, and
radio model as the Python benchmark (`tools/org_categories.py`). Three things are
real instead:

- **Positions and time** come from each drone's MAVLink telemetry. ArduPilot runs in
  lock-step with Gazebo, so its clock is sim time.
- **Motion:** each agent's next kinematic step, 3 s ahead, is sent as a GUIDED position
  setpoint. Take-off is arm plus `NAV_TAKEOFF`; landing is `LAND` over the pad. The client
  never uses RTL, because home is the forest centre.
- **Detection** uses each drone's real gimbal camera (ROS 2 topic), our ArUco geolocator and
  the small-marker decoder.

The inter-UAV and GCS radio link stays our model (`uavx/comms.py`); the organisers leave
that link to the teams. Fair play: only the manifest, the drone's own telemetry and its
camera images are used. The dev tools that read ground truth (`cam_test.py`) are
labelled and are never part of a mission.

## Set-up (once per container)

```bash
cd ~/Downloads/PROJECTS/uav_x_work/organiser_sim
docker run -d --name meity_uav_challenge --network host --gpus all \
  -e NVIDIA_DRIVER_CAPABILITIES=all -e LIBGL_ALWAYS_SOFTWARE= \
  -e DISPLAY="$DISPLAY" -e QT_X11_NO_MITSHM=1 -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v "$PWD:/workspace" -v "$HOME/Downloads/PROJECTS/uav_x_work/uavx latest/uavx_sim:/ace" \
  -w /workspace theamanansari/meity-uav-challenge:latest sleep infinity
docker exec -u 0 meity_uav_challenge bash -c 'printf "{\"file_format_version\":\"1.0.0\",\"ICD\":{\"library_path\":\"libEGL_nvidia.so.0\"}}\n" > /usr/share/glvnd/egl_vendor.d/10_nvidia.json'
docker exec meity_uav_challenge bash .devcontainer/postCreate.sh      # first time; afterwards only its pip line
```

The extra `-v ...:/ace` mount puts our code in the container. The EGL file is the GPU fix
from `ORGANISER_ENV.md`; without it the RTF is 0.03.

## A mission

```bash
docker exec -it meity_uav_challenge bash
source /opt/ros/humble/setup.bash && cd /workspace/uavsim
sed -e "s/count: 4/count: 8/" -e "s/headless: false/headless: true/" scenarios/forest_rescue.yaml > /tmp/ace8.yaml
./bin/uavsim up /tmp/ace8.yaml --team ACE
python3 /ace/gazebo/swarm_client.py                # whole mission; --duration S for a short one
# operator panel: http://localhost:8765  (switch a UAV off, BER slider, blackouts, priority region)
./bin/uavsim down /tmp/ace8.yaml                   # closes and packs the organisers' run log
```

`swarm_client.py` options:

- `--duration S`: search time.
- `--no-faults`: no scripted disturbances.
- `--script f.json`: your own `[t, kind, arg]` disturbance list.
- `--no-camera`: fly without perception.
- `--panel-port 0`: no panel.

The fleet size comes from the manifest. `UAVX_SPARES` sets how many of the drones are
standbys (default 1).

Output goes to `results/gazebo_runs/<UTC>/`: `events.log`, `results.json` (same metrics
as the benchmark), and `detections/*.jpg` (image evidence of every report).

## What has been run in Gazebo

| Test | Result |
|---|---|
| `fly_test.py`, 1 drone: arm, take-off 22 m, 60 m hop, back, LAND | landed **0.01 m** from its pad; RTF 0.95 with 1 drone |
| `cam_test.py`, hover over marker 7 at 15 / 20 / 25 / 30 / 35 m | first detector: 30, 28, 8, 0 frames of 30 (35 m not tried); **with the small-marker decoder: 30, 30, 30, 30, 25 of 30**, median error 0.07–0.13 m |
| `cam_test.py`, flyovers at 8.5 m/s, 20 / 25 / 28 m | marker in 39 / 53 / 57 frames per pass, **0 false detections**, error about 1 m (frame vs telemetry timing) |
| `swarm_client.py`, 2 drones, 180 s search | one at a time on the apron, lane search, **marker 9 found by camera from 22 m, 0.33 m from truth** (scored after the run), carried back and reported 52 s after detection, both landed on their own pads |
| `swarm_client.py` + `fault_drill.py`, 3 drones (2 searchers + standby), 600 s | see below |

### Fault drill (what an evaluator would do by hand)

| Sim time | Action | Swarm reaction |
|---|---|---|
| 150 s | panel: **power UAV1 off** | failsafe: lands in place, powered down at 194 s |
| 250 s | **outside our software**: force-disarm of UAV2 in flight over its second MAVLink port | **watchdog caught it in about 2 s**; same failure path |
| 350 s | panel: **swarm radio blackout 60 s** | radios down and restored at 410 s |
| 420 s | panel: **new high-priority region** | standby UAV3 tasked at once, surveyed it, **imagery at the GCS 140 s after the click** |
| 600 s | end | every surviving UAV landed, GCS confirmed |

The watchdog treats three things as a UAV failure: disarmed in the air, switched out of
GUIDED by someone else, or 10 s without telemetry while the other drones still talk.
Pulling an autopilot process freezes the whole lock-step sim (organisers' manual §9), so
the organisers' practical "cut-off" is the panel or a MAVLink command; both are handled.

## Known gaps

- **No full-length 8-drone mission yet.** At about 0.2 RTF that is about 3.5 h of wall
  time. Run one overnight before the report.
- **Hard failures are slow to notice.** The GCS only presumes a silently dead drone lost
  once its battery would have run out, so the standby takes its strips about 13 min later.
  `UAVX_SHADOW=300` sends the idle standby to sweep the longest-silent strip
  (benchmark: 105/110 instead of 100/110, sites found 1095 instead of 1087), but
  then priority response rises from about 220 s to about 520 s. It is off by default.
- Arming takes 10–35 s of wall time per drone; launches are sequential through the apron.
- About 1 m of geolocation error while moving, from frame/telemetry timing. Interpolating
  telemetry to the image stamp would remove most of it.
- Battery is our model at T_MAX_BATTERY. The SITL battery is not used.
