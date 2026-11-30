"""ROS 2 sensor_msgs/Image -> OpenCV BGR array. Shared by the mission client (swarm_client.py) and
the camera test tool (cam_test.py), so the mission client never imports cam_test.py, which is a
development tool that reads the simulator's ground truth (never part of a judged run)."""

import cv2
import numpy as np


def image_to_bgr(msg):
    a = np.frombuffer(msg.data, np.uint8).reshape(msg.height, msg.step)
    if msg.encoding in ("rgb8", "bgr8"):
        a = a[:, :msg.width * 3].reshape(msg.height, msg.width, 3)
        return cv2.cvtColor(a, cv2.COLOR_RGB2BGR) if msg.encoding == "rgb8" else a.copy()
    if msg.encoding == "mono8":
        return a[:, :msg.width].copy()
    raise ValueError(f"encoding {msg.encoding}")
