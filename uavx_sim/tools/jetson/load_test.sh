#!/bin/bash
# Jetson resource log while the detector runs (budget item: memory, power, temperature, load).
#
#   bash tools/jetson/load_test.sh [frames_dir] [reps]
#
# Runs tegrastats every 500 ms in the background, replays the frames through the
# detector (tools/jetson/replay.py), then summarises CPU/GPU load, RAM, power and
# temperature over the run. Optional concurrent load: set WITH_YOLO=1 to also run the
# YOLOv8n TensorRT server benchmark if ~/jetson_cam is present. WITH_AGENT=1 also runs the
# headless swarm sim (agents + comms + GCS, all drones in one process: a worst case for one
# drone's onboard agent/comms loop) in a loop. PY selects the interpreter (default: ../.venv).
set -e
cd "$(dirname "$0")/../.."
PY=${PY:-$(for v in ../.venv-cuda ../.venv; do [ -x $v/bin/python ] && { echo $v/bin/python; break; }; done)}
PY=${PY:-python3}   # prefers the OpenCV 4.14 build (.venv-cuda, ~26 % faster on the CPU)
FRAMES=${1:-results/gazebo_frames}
REPS=${2:-60}
STAMP=$(date +%Y%m%dT%H%M%S)
LOG=results/jetson/tegrastats_${STAMP}.log
mkdir -p results/jetson
tegrastats --interval 500 --logfile "$LOG" &
TS=$!
sleep 2
if [ "${WITH_YOLO:-0}" = 1 ] && [ -f ~/jetson_cam/yolov8n_fp16.engine ]; then
  $(command -v trtexec || echo /usr/src/tensorrt/bin/trtexec) --loadEngine=$HOME/jetson_cam/yolov8n_fp16.engine --duration=600 >/dev/null 2>&1 &
  YOLO=$!
fi
if [ "${WITH_AGENT:-0}" = 1 ]; then
  ( while :; do "$PY" tools/run_headless.py --seeds 3 >/dev/null 2>&1; done ) &
  AGENT=$!
  sleep 3
fi
"$PY" tools/jetson/replay.py "$FRAMES" --reps "$REPS" --out results/jetson/replay_load_${STAMP}.json
[ -n "$YOLO" ] && kill $YOLO 2>/dev/null || true
[ -n "$AGENT" ] && { pkill -P $AGENT 2>/dev/null; kill $AGENT 2>/dev/null; } || true
sleep 1
tegrastats --stop 2>/dev/null || kill $TS
"$PY" - "$LOG" <<'EOF'
import re, sys, statistics as st
ram, cpu, gpu, pw, tc = [], [], [], [], []
for l in open(sys.argv[1]):
    m = re.search(r"RAM (\d+)/(\d+)MB", l);  ram += [int(m.group(1))] if m else []
    c = re.search(r"CPU \[([^\]]+)\]", l)
    if c:
        v = [int(x.split("%")[0]) for x in c.group(1).split(",") if "%" in x]
        cpu += [sum(v) / len(v)] if v else []
    g = re.search(r"GR3D_FREQ (\d+)%", l); gpu += [int(g.group(1))] if g else []
    p = re.search(r"VDD_IN (\d+)mW", l);   pw += [int(p.group(1))] if p else []
    t = re.search(r"tj@([\d.]+)C", l) or re.search(r"cpu@([\d.]+)C", l); tc += [float(t.group(1))] if t else []
f = lambda v, u: f"mean {st.mean(v):.0f}{u}, max {max(v):.0f}{u}" if v else "n/a"
print(f"samples {len(ram)}: RAM {f(ram,' MB')} | CPU avg {f(cpu,'%')} | GPU {f(gpu,'%')} | "
      f"power {f(pw,' mW')} | temp {f(tc,' C')}")
EOF
echo "log: $LOG"
