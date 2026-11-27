# Perception: ArUco detection and geolocation

Code: `perception/geo.py` (detector, geolocation, tracker), `perception/synth.py`
(synthetic frames), `tools/perception_eval.py` (benchmark), `tests/test_perception.py`.

## Pipeline

camera frame -> OpenCV ArUco `DICT_4X4_50` -> validation (id 0-9, size, reprojection)
-> `SOLVEPNP_IPPE_SQUARE` on the 2.4 m black marker -> camera / gimbal / UAV / world
transform (NED, FRD, MAVLink conventions) -> cross-check against the ground-plane
ray from the marker centre -> `Detection(id, world position, yaw, time, side px,
reprojection error, range, valid + flags, JPEG evidence)`. `MarkerTracker` fuses
frames by median and flags a marker whose detections jump.

Camera: the organisers' 640 x 480, horizontal FOV 2.0 rad. Intrinsics here come from
the FOV only (fx = 205.5 px); **replace them with a real calibration**. The footprint
this gives (62.3 m across at 20 m, 46.7 m at 15 m) matches the organisers' table.

## Benchmark (synthetic frames, CPU of the development PC)

Frames are rendered with the true pose and geolocated with a noisy pose (GPS 0.3 m,
height 0.2 m, attitude 0.7 deg, gimbal 0.5 deg), with lighting changes, motion blur at
5 m/s, sensor noise and canopy clutter. The organisers never put a plate under a canopy,
so the main table has no marker occlusion. 100 marker frames and 20 empty frames per
altitude. **Synthetic frames are easier than Gazebo or real imagery: treat these as an
upper bound until the same test runs on recorded Gazebo frames.**

| Altitude | Marker px | Recall | Wrong id | False detections | Position error median / p95 / max (m) | Organiser's table |
|---|---|---|---|---|---|---|
| 15 m | 32.9 | 96 % | 0 | 0/20 | 0.46 / 1.00 / 1.34 | 30/30 |
| 20 m | 24.7 | 97 % | 0 | 0/20 | 0.70 / 1.20 / 1.42 | 30/30 |
| 25 m | 19.7 | 88 % | 0 | 0/20 | 0.83 / 1.62 / 2.21 | 26/30 |
| 30 m | 16.4 | 86 % | 0 | 0/20 | 0.99 / 2.12 / 4.27 | 30/30 |
| 35 m | 14.1 | 89 % | 0 | 0/20 | 1.03 / 2.16 / 2.80 | 12/30 |
| 40 m | 12.3 | 77 % | 0 | 0/20 | 1.21 / 2.90 / 3.69 | |
| 50 m | 9.9 | 39 % | 0 | 0/20 | 1.25 / 3.03 / 4.75 | |
| 75 m | 6.6 | 0 % | | 0/30 | | |
| 100 m | 4.9 | 0 % | | 0/30 | | |

Findings:
- **Search at 15-25 m.** Recall is highest there and the position error is under 1 m
  median. At 50 m the marker is 10 px and recall falls to 39 %; at 75-100 m nothing is detected.
- **Our synthetic frames are optimistic at 35 m** (89 % against the organisers' 12/30).
  The sim's detection probability therefore uses the organisers' table, not these numbers.
- **Upscaling the detector input 2x** raises recall at 50 m from 39 % to 72 % and at 35 m from
  89 % to 95 %, at about twice the CPU time (about 20 ms against 10 ms here). Measured on the
  Jetson below: 40 ms against 19 ms.
- **The ground-ray position is as good as PnP up to about 25 m and better beyond it**, so
  `Detection.pos` switches to the ray when the marker is under 18 px. PnP stays in use for
  orientation, range and the reprojection check. At 20 m most of the error is telemetry noise.
- **No wrong identifications and no false detections** in 300+ marker-free frames.
- **The JPEG evidence is about 3 kB** (a 160 px crop), far below the 12 kB assumed in the
  communication simulation; the image itself is not the obstacle for the 10 s limit.

## Jetson Orin Nano Super (first measurements, 27 Nov 2026)

Budget line: "NVIDIA Jetson Orin Nano Super Developer Kit, onboard-compute validation for the Stage 2
ArUco detection and geolocation pipeline" (bought from RP Tech, Rs 47,554). Deliverables due 02 Dec 2026:
benchmark scripts, logs, a short findings note and the updated simulator results.

**Set-up.** Orin Nano Super developer kit, power mode 25 W, booting from the 480 GB NVMe SSD.
L4T R39.2.1, JetPack 7.2.2 (CUDA 13.2, TensorRT 11.4). Our code runs in its own venv with the
versions in `requirements.txt` (opencv-contrib 4.11.0, numpy 2.2.6). The JetPack system OpenCV is
4.6, built without CUDA.

**Our pipeline runs unchanged on the Jetson.**
- All 87 unit tests pass (84 s on the Jetson).
- `tools/perception_eval.py --occlusion 0` gives **the same recall, id accuracy, position error and
  false-detection count as the laptop at every altitude**. Only the time changes.

**Detection plus geolocation time per 640 x 480 frame** (the `ms` column of `perception_eval.py`:
ArUco detection, validation, PnP, ground ray and JPEG evidence, on one CPU core):

| Input | Laptop CPU | Jetson CPU | Jetson frame rate | Recall 35 / 40 / 50 m (Jetson) |
|---|---|---|---|---|
| 1x (native) | 3.5 ms | **19 ms** | ~50 fps | 80 % / 68 % / 32 % |
| 2x upscale | | **40 ms** | ~25 fps | 90 % / 85 % / 80 % |

The 2x row comes from a short run (40 marker frames per altitude) and needs the full run to confirm it.

**Person detection (supplementary experiment).** YOLOv8n (COCO), 640 x 640 input:

| Backend on the Jetson | `trtexec` GPU time | Live pipeline inference time |
|---|---|---|
| TensorRT FP16 (GPU) | 4.2 ms (236 fps) | 16.7 ms mean, 18.1 ms p95 |
| TensorRT FP32 (GPU) | 7.9 ms (127 fps) | 24.5 ms mean |
| ONNX Runtime (CPU) | | 125 ms mean |

The live pipeline streams laptop-webcam frames to the Jetson over USB and returns the boxes: 1777 frames at
21 fps, 39 ms round trip. Its inference time is higher than `trtexec` because it includes host-side
copies, and the GPU clocks probably drop between frames (`jetson_clocks` not yet tried).
TensorRT 11 has no `--fp16` build flag, so FP16 needs an FP16 ONNX file (made with `onnxconverter-common`).

**What this says about the simulator's assumptions** (`config.py`, synthetic frames only, so an upper bound):
- `DETECT_RATE_HZ = 2.0` ("the planned Jetson 2 Hz figure") is very conservative.
  The Jetson CPU does detection plus geolocation at about 50 Hz, or 25 Hz with 2x upscale.
  The real limit will be the camera, the telemetry sync and the other onboard processes.
- `GEO_ERR_M = 3.0` (1-sigma per axis) is pessimistic against the measured position error:
  median 0.67 m and p95 1.31 m at 20 m. Gazebo frames must confirm this before the value changes.
- `DETECT_P = 0.85` and the stage 2 `DETECT_CURVE` come from the organisers' table. Keep them until
  the Gazebo-frame benchmark exists. The synthetic recall is optimistic at 35 m (see above).

Code: `~/Downloads/PROJECTS/jetson_cam` (`infer_server.py`, `cam_client.py`, `common.py`), not yet in this repo.
Logs: `results/jetson/`.

## Pending on the Jetson (owed under the approved budget line)

| Budget commitment | Status |
|---|---|
| ArUco detection and geolocation pipeline running on the Jetson | **Done** on synthetic frames (CPU) |
| ...using recorded Gazebo camera frames and vehicle telemetry | **Pending.** Record a ROS 2 bag (`/<drone>/gimbal_cam/image_raw` + `LOCAL_POSITION_NED` + `ATTITUDE`) at 15 / 20 / 25 / 30 / 50 m from the organisers' sim, then replay it on the Jetson |
| ...alongside tracking, timestamped target reporting and the swarm-agent / communication processes | **Pending.** Run `MarkerTracker`, the report path and the agent / comms loop at the same time as detection |
| Compare CPU and CUDA / TensorRT inference | **Partly done.** ArUco runs on the CPU only. YOLOv8n has CPU vs TensorRT FP32 / FP16 numbers. Pending: CUDA-assisted ArUco preprocessing, which needs OpenCV built with CUDA (the JetPack OpenCV 4.6 has none) |
| Record latency, throughput, detection quality **and memory use under concurrent load** | **Partly done.** Latency (mean, p95), throughput and quality are recorded. Pending: p99, memory, CPU / GPU load, power and temperature (`tegrastats`), all under concurrent load |
| Person-detection model (supplementary) | **Done.** YOLOv8n with TensorRT FP16 / FP32 and an ONNX Runtime CPU baseline |
| RESULT: measured latency and error replace the assumed simulator values (2 Hz, 0.85 recall, 3 m), then re-run the benchmark | **Pending.** Needs the Gazebo-frame numbers first, then update `DETECT_RATE_HZ`, `GEO_ERR_M` (and `DETECT_CURVE` if justified) and re-run `version_stats.py` and the stage 2 benchmark |
| DELIVERABLES by 02 Dec: scripts, logs, findings note, updated simulator results | **Partly done.** Logs are in `results/jetson/` and this section is the start of the note. Pending: move the benchmark scripts into `tools/`, add a Jetson replay script for the bag, update the simulator results |
| Final judging remains runnable without the Jetson | Holds: nothing in the simulator depends on the Jetson |

Also worth doing: the full-length 2x-upscale run; `sudo jetson_clocks` and the 15 W mode to bound the
latency; and the ESP32-to-Jetson serial link (TEAM_PLAN, Adhvik).

## Not yet done

- Real calibration (intrinsics, distortion, extrinsics) and confirmation that 115 deg is the horizontal FOV.
- The same benchmark on recorded Gazebo frames with ground truth, with tree occlusion, shadows and aliasing.
- The rest of the Jetson benchmark: see "Pending on the Jetson" above.
- The marker-id to site-category mapping (to be obtained from the organisers).
