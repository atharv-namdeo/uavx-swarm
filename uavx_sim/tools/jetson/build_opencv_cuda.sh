#!/bin/bash
# Build OpenCV 4.14.0 + contrib with CUDA (Orin, sm_87) into ~/opencv-cuda and a separate venv.
set -euo pipefail
V=4.14.0
SRC=~/opencv-build; PREFIX=~/opencv-cuda; VENV=~/uavx/.venv-cuda
mkdir -p $SRC && cd $SRC
echo "[$(date +%T)] deps"
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq build-essential cmake ninja-build git pkg-config \
  libjpeg-dev libpng-dev libtiff-dev python3-dev python3-venv >/dev/null
[ -d opencv ] || git clone -q --depth 1 -b $V https://github.com/opencv/opencv.git
[ -d opencv_contrib ] || git clone -q --depth 1 -b $V https://github.com/opencv/opencv_contrib.git
[ -d $VENV ] || python3 -m venv $VENV
$VENV/bin/pip install -q "numpy==2.2.6"
mkdir -p build && cd build
echo "[$(date +%T)] cmake"
cmake -G Ninja ../opencv -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$PREFIX \
  -DOPENCV_EXTRA_MODULES_PATH=../opencv_contrib/modules \
  -DWITH_CUDA=ON -DCUDA_ARCH_BIN=8.7 -DCUDA_ARCH_PTX= -DWITH_CUDNN=OFF -DOPENCV_DNN_CUDA=OFF -DCUDA_FAST_MATH=ON \
  -DBUILD_LIST=core,imgproc,imgcodecs,calib3d,features2d,flann,objdetect,aruco,cudev,cudaarithm,cudaimgproc,cudafilters,cudawarping,python3 \
  -DBUILD_TESTS=OFF -DBUILD_PERF_TESTS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_opencv_apps=OFF -DWITH_GTK=OFF -DWITH_QT=OFF \
  -DPYTHON3_EXECUTABLE=$VENV/bin/python -DOPENCV_PYTHON3_INSTALL_PATH=$($VENV/bin/python -c 'import sysconfig;print(sysconfig.get_paths()["platlib"])') \
  > cmake.log 2>&1 || { tail -40 cmake.log; exit 1; }
grep -E "NVIDIA CUDA|To be built" cmake.log | head -5
echo "[$(date +%T)] build"
ninja -j5 > ninja.log 2>&1 || { tail -40 ninja.log; exit 1; }
ninja install > install.log 2>&1
echo "[$(date +%T)] check"
$VENV/bin/python -c "import cv2;print(cv2.__version__,'cuda devices:',cv2.cuda.getCudaEnabledDeviceCount())"
echo BUILD_DONE
