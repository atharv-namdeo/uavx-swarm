"""Perception for UAV-X Stage 2: ArUco detection + geolocation (geo.py) and a
synthetic frame renderer for testing it without Gazebo (synth.py)."""
from .geo import (ArucoGeolocator, Camera, Detection, MarkerTracker, Pose,  # noqa: F401
                  MARKER_SIDE_M, PLATE_SIDE_M, pixel_to_ground, project)
