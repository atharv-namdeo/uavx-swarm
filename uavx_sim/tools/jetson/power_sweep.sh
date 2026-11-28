#!/bin/bash
# Power-mode sweep: detector replay + YOLO TensorRT on the GPU, per mode. Restores 25W + normal clocks.
cd ~/uavx/uavx_sim
export PY=~/uavx/.venv-cuda/bin/python WITH_YOLO=1
sudo jetson_clocks --store /tmp/jc_store.conf >/dev/null 2>&1
run(){ echo "=== $1"; sudo nvpmodel -q | head -1; sleep 10
  bash tools/jetson/load_test.sh results/gazebo_frames 20 2>&1 | grep -E "^aruco\+small_1x:|samples" ; }
echo no | sudo nvpmodel -m 0 >/dev/null 2>&1; run "15W"
echo no | sudo nvpmodel -m 1 >/dev/null 2>&1; run "25W"
echo no | sudo nvpmodel -m 2 >/dev/null 2>&1; run "MAXN_SUPER"
sudo jetson_clocks; run "MAXN_SUPER + jetson_clocks"
sudo jetson_clocks --restore /tmp/jc_store.conf >/dev/null 2>&1
echo no | sudo nvpmodel -m 1 >/dev/null 2>&1; echo "restored: $(sudo nvpmodel -q | head -1)"
