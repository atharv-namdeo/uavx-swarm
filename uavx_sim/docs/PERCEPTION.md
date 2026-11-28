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
That test has now been run (see "Jetson results on recorded Gazebo frames" below). On real Gazebo frames,
ArUco alone gets 87 % at 25 m and 0 % at 30-35 m, so the 25-30 m rows of this table are optimistic
for plain ArUco. With the small-marker decoder (the default) recall is 100 % at every altitude.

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

## Jetson results on recorded Gazebo frames (28 Nov 2026)

Data: 500 camera frames + telemetry recorded in the organisers' Gazebo world (`gazebo/cam_test.py --save 100`),
100 per altitude hovering over marker 4 at 15 / 20 / 25 / 30 / 35 m, in `results/gazebo_frames_100/`.
Replayed through the onboard detector with `tools/jetson/replay.py`. Jetson: JetPack 7.2.2, 25 W mode,
OpenCV 4.14.0 built on the board (`tools/jetson/build_opencv_cuda.sh`).

| Detector | Recall 15 / 20 / 25 / 30 / 35 m | Wrong id | Error median (m) | Jetson p50 / p99 (ms) |
|---|---|---|---|---|
| ArUco only | 100 / 100 / 87 / 0 / 0 | 0 | 0.04-0.07 | 11.7 / 14.2 |
| **ArUco + small-marker decoder (default)** | **100 / 100 / 100 / 100 / 100** | **0** | **0.04 / 0.05 / 0.07 / 0.07 / 0.10** | **23.1 / 26.8** |
| ArUco 2x upscale | 100 / 96 / 46 / 1 / 10 | 0 | 0.02-0.04 | 24.7 / 30.1 |
| ArUco + decoder, 2x upscale | 100 / 100 / 100 / 100 / 100 | 0 | 0.02-0.10 | 35.4 / 40.8 |

Laptop (Ryzen 7 8745HX), same frames: default detector 6.6 ms p50.
Files: `results/jetson/replay_jetson_500f_20261128.json`, `replay_laptop_500f_20261128.json`.

**Under full onboard load.** The detector ran together with YOLOv8n (TensorRT FP16, GPU) and the swarm
agent/comms/GCS loop (the whole 8-drone sim in one process, a worst case for one drone), with `tegrastats`
every 500 ms (`tools/jetson/load_test.sh`, `WITH_YOLO=1 WITH_AGENT=1`):
default detector **29.4 ms p50 / 35.6 ms p99** (about 34 fps); RAM 2.0 GB mean, 2.1 GB max of 7.5 GB;
CPU 83 % mean; GPU 98 %; board power 19.2 W mean, 19.6 W max; junction 63 C mean, 67 C max
(`results/jetson/tegrastats_20261128T110253.log`). The 10 Hz camera gives 100 ms per frame, so the
detector uses about a third of the budget at p99 under full load.

**Power modes** (detector + YOLO on the GPU, `tools/jetson/power_sweep.sh`, 15-frame set):

| Mode | Detector p50 / p99 (ms) | Power mean / max (W) | Max temp (C) |
|---|---|---|---|
| 15W | 17.9 / 22.1 | 12.8 / 14.0 | 52 |
| 25W | 19.1 / 23.5 | 17.7 / 19.5 | 58 |
| MAXN_SUPER | 15.9 / 20.2 | 19.8 / 21.9 | 61 |
| MAXN_SUPER + jetson_clocks | 15.9 / 20.5 | 20.1 / 21.9 | 63 |

Even 15 W keeps the detector within a quarter of the frame budget; `jetson_clocks` adds nothing.

**CPU vs CUDA (benchmark B)** (`replay.py --cuda`, 15-frame set): moving colour conversion and upscaling
to the GPU is **2-7 ms slower** in every variant (default detector 18.3 ms CPU vs 20.4 ms CUDA), because
the copy to and from the GPU costs more than it saves; OpenCV has no CUDA ArUco. Keep ArUco on the CPU and
the GPU for neural models: YOLOv8n TensorRT FP16 4.2 ms (trtexec), FP32 7.9 ms, ONNX Runtime CPU 125 ms.
The OpenCV 4.14 build is also about 26 % faster on the CPU than the 4.11 pip wheel (18.3 vs 24.7 ms).

**Simulator values replaced** (organiser world, `config.py`): `DETECT_RATE_HZ` 2 -> 10 Hz (the camera,
not the Jetson, is the limit) and `GEO_ERR_M` 3.0 -> 1.0 m (0.04-0.10 m hovering, about 1 m moving).
`DETECT_CURVE` was already the Gazebo-measured table and is confirmed. The 110-run organiser benchmark on the
same seeds: 110/110 pass and 1100/1100 sites reported both before and after; spawn-to-GCS 290.8 -> 290.4 s,
priority response 422 -> 404 s (`results/bench_20261128/`). Detection is not the bottleneck; carrying the
reports back to the GCS over a 50 m radio is.

### Budget commitments

| Budget commitment | Status |
|---|---|
| ArUco detection and geolocation pipeline on the Jetson | **Done** |
| ...using recorded Gazebo camera frames and vehicle telemetry | **Done**: 500 frames, 15-35 m |
| ...alongside tracking, timestamped target reporting and the swarm-agent / communication processes | **Done**: full-load run above |
| Compare CPU and CUDA / TensorRT inference | **Done**: benchmark B and YOLOv8n CPU / FP32 / FP16 |
| Latency, throughput, detection quality and memory use under concurrent load | **Done**: p50 / p95 / p99, fps, recall, error, RAM, CPU, GPU, power, temperature |
| Person-detection model (supplementary) | **Done** |
| Measured values replace the assumed simulator values, benchmark re-run | **Done** |
| Deliverables: scripts, logs, findings note, updated simulator results | **Done**: `tools/jetson/`, `results/jetson/`, this section, `results/bench_20261128/` |
| Final judging remains runnable without the Jetson | Holds |

Not covered: real (non-simulated) camera imagery; a moving-camera Gazebo recording with the same
100-frame depth (earlier flyovers gave about 1 m error from frame/telemetry timing); the ESP32 link from
the Jetson (`tools/jetson/esp_bridge.py` is written, untested without a board on the Jetson).

## Not yet done

- Real calibration (intrinsics, distortion, extrinsics) and confirmation that 115 deg is the horizontal FOV.
- Recorded Gazebo frames with tree occlusion (the organisers never place a marker under canopy).
- The marker-id to site-category mapping (to be obtained from the organisers).
