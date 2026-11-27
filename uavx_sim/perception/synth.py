"""Synthetic camera frames for validating the ArUco pipeline without Gazebo.

A frame is rendered with the SAME camera model and transforms as the detector
(perception.geo), so it checks the detector, PnP, and the geolocation chain end
to end, but NOT the conventions themselves: tests/test_perception.py checks
those independently (a marker ahead of the UAV must appear in the upper half
of the image, etc.).

What is modelled: the 3 m white plate with the 2.4 m black marker, grass
texture with dark canopy blobs, optional canopy occlusion of the marker,
motion blur, lighting gain, Gaussian sensor noise, 3x supersampling (so small
markers alias the way a real sensor integrates them).
What is NOT modelled: lens distortion, rolling shutter, real forest shadows,
specular glare. Real Gazebo frames will be harder than these.
"""

import math

import cv2
import numpy as np

from . import geo

_DICT = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
SS = 3                                  # supersampling factor
_PLATE_PX = 600                         # 200 px per metre of the 3 m plate
_MARK_PX = 480                          # the 2.4 m black marker inside it


def plate_image(marker_id):
    plate = np.full((_PLATE_PX, _PLATE_PX), 235, np.uint8)       # white plate, not pure 255
    mk = cv2.aruco.generateImageMarker(_DICT, marker_id, _MARK_PX)
    o = (_PLATE_PX - _MARK_PX) // 2
    plate[o:o + _MARK_PX, o:o + _MARK_PX] = mk
    return plate


def plate_corners_world(centre_ned, yaw, down_offset=0.0):
    """World NED corners (TL, TR, BR, BL of the plate image) for a plate at
    `centre_ned` whose x axis points `yaw` from north toward east."""
    h = geo.PLATE_SIDE_M / 2.0
    xm = np.array([math.cos(yaw), math.sin(yaw), 0.0])
    ym = np.array([math.sin(yaw), -math.cos(yaw), 0.0])         # "up" of the plate image (see geo.py)
    c = np.asarray(centre_ned, float) + np.array([0, 0, down_offset])
    return np.array([c - h * xm + h * ym, c + h * xm + h * ym,
                     c + h * xm - h * ym, c - h * xm - h * ym])


def _background(w, h, rng):
    base = rng.normal(0, 1, (h // 16 + 1, w // 16 + 1)).astype(np.float32)
    base = cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)
    grass = np.zeros((h, w, 3), np.float32)
    grass[..., 0] = 55 + 10 * base            # B
    grass[..., 1] = 105 + 18 * base           # G
    grass[..., 2] = 60 + 10 * base            # R
    for _ in range(int(rng.integers(6, 14))):                    # dark canopy / shadow blobs
        cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
        r = int(rng.integers(h // 14, h // 5))
        cv2.circle(grass, (cx, cy), r, (25, 55, 30), -1)
    return np.clip(grass, 0, 255)


def render(cam, pose, marker_id, centre_ned, yaw, rng, occlude=0.0, blur_px=0.0, gain=1.0,
           noise=3.0, mount=None):
    """Render one frame (BGR, cam.width x cam.height). `marker_id` None = empty ground."""
    W, H = cam.width * SS, cam.height * SS
    big = geo.Camera(W, H, cam.hfov, cam.fx * SS, cam.fy * SS, cam.cx * SS, cam.cy * SS,
                     lever_body=cam.lever_body)
    img = _background(W, H, rng)
    if marker_id is not None:
        corners = plate_corners_world(centre_ned, yaw)
        uv, depth = geo.project(big, pose, corners, mount)
        if np.all(depth > 0):
            src = np.float32([[0, 0], [_PLATE_PX, 0], [_PLATE_PX, _PLATE_PX], [0, _PLATE_PX]])
            hmat = cv2.getPerspectiveTransform(src, uv.astype(np.float32))
            warped = cv2.warpPerspective(plate_image(marker_id), hmat, (W, H),
                                         flags=cv2.INTER_AREA)
            mask = cv2.warpPerspective(np.full((_PLATE_PX, _PLATE_PX), 255, np.uint8), hmat, (W, H))
            m = (mask > 127)
            img[m] = np.repeat(warped[..., None], 3, axis=2)[m]
            if occlude > 0:                                      # a canopy blob over part of the marker
                c = uv.mean(axis=0)
                span = float(np.linalg.norm(uv[0] - uv[2]))
                ang = rng.uniform(0, 2 * math.pi)
                off = (0.5 - occlude) * span * 0.5
                cv2.circle(img, (int(c[0] + off * math.cos(ang)), int(c[1] + off * math.sin(ang))),
                           int(span * 0.35), (25, 55, 30), -1)
    img = cv2.resize(img, (cam.width, cam.height), interpolation=cv2.INTER_AREA)
    if blur_px > 0.3:
        k = int(round(blur_px)) | 1
        kern = np.zeros((k, k), np.float32)
        kern[k // 2, :] = 1.0 / k
        a = rng.uniform(0, 180)
        rot = cv2.getRotationMatrix2D((k / 2 - 0.5, k / 2 - 0.5), a, 1.0)
        kern = cv2.warpAffine(kern, rot, (k, k))
        kern /= max(kern.sum(), 1e-6)
        img = cv2.filter2D(img, -1, kern)
    img = img * gain + rng.normal(0, noise, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)
