"""ArUco detection and geolocation for UAV-X Stage 2.

Pipeline (one frame):
    image -> OpenCV ArUco (DICT_4X4_50) -> marker validation -> SOLVEPNP_IPPE_SQUARE
          -> camera / gimbal / UAV / world transform -> geolocation validation
          -> Detection(id, world position, yaw, time, quality, JPEG evidence)

Frames and conventions (the same as MAVLink / ArduPilot, so the telemetry can
be fed in unchanged):
    world  NED   x north, y east, z DOWN (LOCAL_POSITION_NED)
    body   FRD   x forward, y right, z down; attitude = ATTITUDE roll/pitch/yaw
                 with R_world_body = Rz(yaw) Ry(pitch) Rx(roll)
    gimbal       roll/pitch/yaw relative to the body; pitch -90 deg = straight
                 down (the MAV_CMD_DO_MOUNT_CONTROL used in the manual, section 7)
    camera       OpenCV optical frame: x right, y down, z forward (along the axis)
With the gimbal at pitch -90 and yaw 0 the image top points along the UAV's
heading (a marker ahead of the UAV appears in the upper half of the image).

Camera (organiser's manual, section 7): 640 x 480, horizontal FOV 2.0 rad,
no distortion model published, so intrinsics here come from the FOV and are
to be REPLACED by a real calibration. Marker (section 9): DICT_4X4_50, ids 0-9,
black marker 2.4 m across on a 3 m white plate.

Fair play (section 13): this module only uses the image and the UAV's own
telemetry. It never reads simulator ground truth.
"""

import math
from dataclasses import dataclass, field

import cv2
import numpy as np

from .small_marker import detect_small

MARKER_SIDE_M = 2.4            # black marker (the ArUco "outer border" edge), not the 3 m plate
PLATE_SIDE_M = 3.0
VALID_IDS = frozenset(range(10))
RAY_BELOW_PX = 18.0           # marker smaller than this in the image: use the ground-ray position


# ----------------------------------------------------------------- rotations
def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def r_world_body(roll, pitch, yaw):
    return rz(yaw) @ ry(pitch) @ rx(roll)


# body -> camera axes for a camera looking along body +x (forward):
# camera x = body y (right), camera y = body z (down), camera z = body x (forward)
_R_BODY_CAM0 = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)


def r_body_cam(g_roll=0.0, g_pitch=-math.pi / 2, g_yaw=0.0, mount=None):
    """Camera orientation in the body frame for a gimbal at the given angles
    (radians), plus an optional fixed mounting rotation (extrinsic calibration)."""
    r = rz(g_yaw) @ ry(g_pitch) @ rx(g_roll) @ _R_BODY_CAM0
    return r if mount is None else r @ mount


# -------------------------------------------------------------------- camera
@dataclass
class Camera:
    width: int = 640
    height: int = 480
    hfov: float = 2.0                     # rad, horizontal (to be confirmed with the organisers)
    fx: float = 0.0
    fy: float = 0.0
    cx: float = 0.0
    cy: float = 0.0
    dist: np.ndarray = field(default_factory=lambda: np.zeros(5))
    lever_body: tuple = (0.0, 0.0, 0.10)  # camera position relative to the UAV origin (FRD, m)

    def __post_init__(self):
        if not self.fx:
            self.fx = (self.width / 2.0) / math.tan(self.hfov / 2.0)
            self.fy = self.fx             # square pixels
        if not self.cx:
            self.cx, self.cy = self.width / 2.0, self.height / 2.0

    @property
    def K(self):
        return np.array([[self.fx, 0, self.cx], [0, self.fy, self.cy], [0, 0, 1]], float)

    def footprint_m(self, height):
        """Ground footprint (across, along) in metres of a nadir camera at `height`."""
        w = 2.0 * height * math.tan(self.hfov / 2.0)
        return w, w * self.height / self.width

    def marker_px(self, height, side=MARKER_SIDE_M):
        return side * self.fx / height


@dataclass
class Pose:
    """UAV telemetry for one frame (NED / FRD, radians)."""
    t: float
    pos: tuple                            # north, east, down (m)
    roll: float = 0.0
    pitch: float = 0.0
    yaw: float = 0.0
    g_roll: float = 0.0
    g_pitch: float = -math.pi / 2
    g_yaw: float = 0.0


def camera_pose(cam, pose, mount=None):
    """(R_world_cam, camera centre in the world) for a telemetry sample."""
    rb = r_world_body(pose.roll, pose.pitch, pose.yaw)
    rc = rb @ r_body_cam(pose.g_roll, pose.g_pitch, pose.g_yaw, mount)
    centre = np.asarray(pose.pos, float) + rb @ np.asarray(cam.lever_body, float)
    return rc, centre


def project(cam, pose, world_pts, mount=None):
    """Pixel coordinates of world points (N x 3, NED) -- used by the synthetic renderer."""
    rc, c = camera_pose(cam, pose, mount)
    pc = (np.asarray(world_pts, float) - c) @ rc          # = rc^T (p - c) per row
    uv = np.stack([cam.fx * pc[:, 0] / pc[:, 2] + cam.cx, cam.fy * pc[:, 1] / pc[:, 2] + cam.cy], 1)
    return uv, pc[:, 2]


def pixel_to_ground(cam, pose, uv, plane_down, mount=None):
    """Intersect the viewing ray of pixel `uv` with the horizontal plane z = plane_down (NED).
    The marker-centre geolocation that needs NO marker size, used as a cross-check."""
    rc, c = camera_pose(cam, pose, mount)
    d = rc @ np.array([(uv[0] - cam.cx) / cam.fx, (uv[1] - cam.cy) / cam.fy, 1.0])
    if abs(d[2]) < 1e-6:
        return None
    s = (plane_down - c[2]) / d[2]
    return None if s <= 0 else c + s * d


# ---------------------------------------------------------------- detections
@dataclass
class Detection:
    marker_id: int
    t: float
    pos_pnp: tuple                  # world NED of the marker centre from PnP
    pos_ray: tuple                  # world NED from the ground-plane ray (cross-check)
    yaw: float                      # marker orientation, rad from north, clockwise
    side_px: float                  # mean edge length of the detected marker in pixels
    reproj_px: float                # RMS corner reprojection error of the PnP solution
    range_m: float                  # camera-to-marker distance from PnP
    valid: bool
    flags: tuple = ()
    jpeg: bytes = b""               # image evidence (crop around the marker)

    @property
    def pos(self):
        """Best position estimate. Measured on synthetic frames (docs/PERCEPTION.md):
        PnP and the ground-plane ray agree up to ~25 m, above that the ray is
        clearly better (the marker is only a few pixels, so its pose is noisy);
        PnP is kept for orientation, range and the reprojection check."""
        use_ray = self.side_px < RAY_BELOW_PX and not any(math.isnan(v) for v in self.pos_ray)
        return self.pos_ray if use_ray else self.pos_pnp


class ArucoGeolocator:
    """Frame in, validated marker detections out."""

    def __init__(self, cam=None, ground_down=0.0, max_reproj_px=2.5, min_side_px=8.0,
                 max_pnp_ray_m=None, upscale=1.0, jpeg_quality=70, evidence_px=160,
                 mount=None, small=True, small_max_err=0):
        self.cam = cam or Camera()
        self.small = small                       # plate-guided decoder for markers < ~20 px
        self.small_max_err = small_max_err
        self.ground_down = ground_down           # NED z of the marker plane (terrain height, up is negative)
        self.max_reproj_px = max_reproj_px
        self.min_side_px = min_side_px
        self.max_pnp_ray_m = max_pnp_ray_m       # None: max(1 m, 8 % of the camera height)
        self.upscale = upscale
        self.prep = None                         # callable(image, scale) -> (gray, work); None = CPU
        self.jpeg_quality = jpeg_quality
        self.evidence_px = evidence_px
        self.mount = mount
        d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        p = cv2.aruco.DetectorParameters()
        p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        p.minMarkerPerimeterRate = 0.02          # small markers from high up
        p.adaptiveThreshWinSizeMin = 3
        p.adaptiveThreshWinSizeMax = 33
        p.adaptiveThreshWinSizeStep = 6
        self.detector = cv2.aruco.ArucoDetector(d, p)
        h = MARKER_SIDE_M / 2.0                  # OpenCV order: TL, TR, BR, BL; marker frame x right, y up
        self.obj = np.array([[-h, h, 0], [h, h, 0], [h, -h, 0], [-h, -h, 0]], np.float32)

    # ------------------------------------------------------------------ frame
    def process(self, image, pose):
        """Detect every marker in `image` taken at telemetry `pose`."""
        scale = self.upscale
        if self.prep is not None:                # optional accelerated preprocessing (Jetson CUDA bench)
            gray, work = self.prep(image, scale)
        else:
            gray = image if image.ndim == 2 else cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            work = gray if scale == 1.0 else cv2.resize(gray, None, fx=scale, fy=scale,
                                                        interpolation=cv2.INTER_CUBIC)
        corners, ids, _ = self.detector.detectMarkers(work)
        out = []
        if ids is not None:
            for c, i in zip(corners, ids.ravel()):
                out.append(self._one(image, c.reshape(4, 2) / scale, int(i), pose))
        if self.small:
            # Markers too small for OpenCV's contour stage (25-30 m): plate-guided grid
            # decoder (perception/small_marker.py), positioned by the ground-plane ray.
            have = {d.marker_id for d in out if d.valid}
            for mid, box, centre_px, side, err in detect_small(gray, max_err=self.small_max_err):
                if mid in have or mid not in VALID_IDS:
                    continue
                ray = pixel_to_ground(self.cam, pose, centre_px, self.ground_down, self.mount)
                if ray is None:
                    continue
                out.append(Detection(mid, pose.t, tuple(ray), tuple(ray), math.nan, side, 0.0,
                                     float(np.linalg.norm(ray - camera_pose(self.cam, pose, self.mount)[1])),
                                     True, ("small_decoder", f"bit_errors={err}"),
                                     self._evidence(image, centre_px, side)))
        return out

    def _one(self, image, px, marker_id, pose):
        cam = self.cam
        flags = []
        if marker_id not in VALID_IDS:
            flags.append("invalid_id")
        side = float(np.mean([np.linalg.norm(px[k] - px[(k + 1) % 4]) for k in range(4)]))
        if side < self.min_side_px:
            flags.append("small_marker")
        ok, rvec, tvec = cv2.solvePnP(self.obj, px.astype(np.float32), cam.K, cam.dist,
                                      flags=cv2.SOLVEPNP_IPPE_SQUARE)
        if not ok:
            return Detection(marker_id, pose.t, (math.nan,) * 3, (math.nan,) * 3, math.nan, side,
                             math.inf, math.nan, False, tuple(flags + ["pnp_failed"]))
        proj, _ = cv2.projectPoints(self.obj, rvec, tvec, cam.K, cam.dist)
        reproj = float(np.sqrt(np.mean(np.sum((proj.reshape(4, 2) - px) ** 2, axis=1))))
        if reproj > self.max_reproj_px:
            flags.append("high_reprojection_error")
        rc, centre = camera_pose(cam, pose, self.mount)
        t = tvec.reshape(3)
        pos_pnp = centre + rc @ t
        if t[2] <= 0:
            flags.append("behind_camera")
        centre_px = px.mean(axis=0)
        ray = pixel_to_ground(cam, pose, centre_px, self.ground_down, self.mount)
        pos_ray = ray if ray is not None else np.full(3, math.nan)
        tol = self.max_pnp_ray_m or max(1.0, 0.08 * abs(self.ground_down - centre[2]))
        if ray is not None and math.hypot(*(pos_pnp[:2] - pos_ray[:2])) > tol:
            flags.append("pnp_ray_mismatch")
        rm, _ = cv2.Rodrigues(rvec)
        x_world = rc @ rm[:, 0]                         # marker x axis in the world
        yaw = math.atan2(x_world[1], x_world[0])        # from north (x), clockwise toward east (y)
        valid = not any(f in flags for f in ("invalid_id", "high_reprojection_error", "pnp_failed",
                                             "behind_camera", "pnp_ray_mismatch"))
        return Detection(marker_id, pose.t, tuple(pos_pnp), tuple(pos_ray), yaw, side, reproj,
                         float(np.linalg.norm(t)), valid, tuple(flags),
                         self._evidence(image, centre_px, side))

    def _evidence(self, image, centre_px, side):
        """JPEG crop around the marker: the image evidence sent with the report."""
        h, w = image.shape[:2]
        half = max(self.evidence_px // 2, int(side * 1.2))
        x0, y0 = int(max(0, centre_px[0] - half)), int(max(0, centre_px[1] - half))
        x1, y1 = int(min(w, centre_px[0] + half)), int(min(h, centre_px[1] + half))
        crop = image[y0:y1, x0:x1]
        if crop.size == 0:
            return b""
        ok, buf = cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])
        return buf.tobytes() if ok else b""


class MarkerTracker:
    """Fuses detections of the same marker over frames and flags inconsistency
    (a marker that jumps is not a stable detection)."""

    def __init__(self, max_spread_m=8.0, min_frames=1):
        self.max_spread_m = max_spread_m
        self.min_frames = min_frames
        self.obs = {}                   # id -> list of Detection (valid ones)
        self.rejected = {}              # id -> count of invalid detections

    def add(self, det):
        if not det.valid:
            self.rejected[det.marker_id] = self.rejected.get(det.marker_id, 0) + 1
            return None
        lst = self.obs.setdefault(det.marker_id, [])
        lst.append(det)
        return self.estimate(det.marker_id)

    def estimate(self, marker_id):
        lst = self.obs.get(marker_id, [])
        if len(lst) < self.min_frames:
            return None
        pts = np.array([d.pos_pnp for d in lst])
        med = np.median(pts, axis=0)
        spread = float(np.max(np.hypot(pts[:, 0] - med[0], pts[:, 1] - med[1])))
        best = min(lst, key=lambda d: d.reproj_px)
        return {"id": marker_id, "pos": tuple(med), "frames": len(lst), "spread_m": spread,
                "consistent": spread <= self.max_spread_m, "t": lst[-1].t,
                "reproj_px": best.reproj_px, "jpeg": best.jpeg}
