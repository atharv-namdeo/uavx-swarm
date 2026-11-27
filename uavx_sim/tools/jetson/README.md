# Jetson Orin Nano Super: live detection benchmark scripts

Laptop webcam (or any camera) -> JPEG over TCP -> Jetson runs YOLOv8n -> boxes and timings back.
Results are in `../../results/jetson/` and `../../docs/PERCEPTION.md` ("Jetson Orin Nano Super").

| File | Runs on | What it does |
|---|---|---|
| `infer_server.py` | Jetson | receives frames, runs YOLOv8n (`--backend ort` ONNX Runtime CPU, or `--backend trt --engine yolov8n_fp16.engine` TensorRT GPU), returns detections + timings |
| `cam_client.py` | laptop | streams camera frames to the Jetson (`--host`, default `192.168.55.1`, the Jetson's USB link) and prints round-trip timings |
| `common.py` | both | message framing, letterbox, YOLO post-processing |

Model files are not in git: export `yolov8n.onnx` from `../../models/yolov8n.pt` with Ultralytics
(`yolo export model=yolov8n.pt format=onnx opset=12`), then build the TensorRT engine on the Jetson
with `trtexec --onnx=yolov8n_fp16.onnx --saveEngine=yolov8n_fp16.engine`.

Still to add: a replay script for recorded Gazebo frames + telemetry through `perception.geo.ArucoGeolocator`.
