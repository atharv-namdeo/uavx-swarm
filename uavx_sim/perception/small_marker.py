"""Small-marker decoder for ArUco 4x4_50 on a white plate (the organisers' sites).

From 25-30 m the 2.4 m marker is only 15-20 px across (about 3 px per cell), too
small for OpenCV's ArUco contour stage, but the 3 m white plate around it is still
a clean bright square. So: find bright square blobs -> rotated rectangle of the
plate -> warp the inner 0.8 x plate (the marker) to a 6 x 6 cell grid -> sample
cell centres -> match the 4 x 4 payload against the dictionary in all four
rotations (Hamming distance <= max_err, border cells must be dark).

Only uses the image. Returns (id, corners_px[4x2], centre_px, side_px, err) so the
caller can geolocate the centre with the ground-plane ray (perception.geo).
"""

import cv2
import numpy as np

_D = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
_CODES = {}
for _i in range(10):
    _img = cv2.aruco.generateImageMarker(_D, _i, 6)        # 6 x 6: 1-cell border + 4 x 4 payload
    bits = (_img[1:5, 1:5] > 127).astype(np.uint8)
    _CODES[_i] = [np.rot90(bits, k) for k in range(4)]


def _plates(gray, min_px=9, max_px=90):
    thr = max(150, int(np.percentile(gray, 99.3)))
    t = cv2.threshold(gray, thr, 255, cv2.THRESH_BINARY)[1]
    t = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    cnts, _ = cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in cnts:
        (cx, cy), (w, h), ang = cv2.minAreaRect(c)
        if not (min_px <= w <= max_px and min_px <= h <= max_px and 0.75 < w / h < 1.33):
            continue
        if cv2.contourArea(c) < 0.6 * w * h:
            continue
        out.append(((cx, cy), (w, h), ang))
    return out


def decode(gray, rect, inner=0.8, max_err=1):
    (cx, cy), (w, h), ang = rect
    box = cv2.boxPoints(((cx, cy), (w * inner, h * inner), ang)).astype(np.float32)
    n = 60
    dst = np.array([[0, n - 1], [0, 0], [n - 1, 0], [n - 1, n - 1]], np.float32)
    best = None
    for shift in range(4):                     # boxPoints order is arbitrary: try each start corner
        src = np.roll(box, shift, axis=0)
        warp = cv2.warpPerspective(gray, cv2.getPerspectiveTransform(src, dst), (n, n),
                                   flags=cv2.INTER_LINEAR)
        cell = n / 6.0
        vals = np.array([[warp[int((r + 0.5) * cell) - 2:int((r + 0.5) * cell) + 3,
                               int((c + 0.5) * cell) - 2:int((c + 0.5) * cell) + 3].mean()
                          for c in range(6)] for r in range(6)])
        lo, hi = vals.min(), vals.max()
        if hi - lo < 25:
            continue
        bits = (vals > (lo + hi) / 2.0).astype(np.uint8)
        border = np.concatenate([bits[0], bits[5], bits[1:5, 0], bits[1:5, 5]])
        if border.sum() > 1:                   # the marker border must be black
            continue
        payload = bits[1:5, 1:5]
        for mid, rots in _CODES.items():
            for r in rots:
                e = int(np.sum(payload != r))
                if e <= max_err and (best is None or e < best[4]):
                    side = (w + h) / 2.0 * inner
                    best = (mid, box, np.array([cx, cy]), side, e)
            if best is not None and best[4] == 0:
                return best
    return best


def detect_small(image, max_err=1):
    gray = image if image.ndim == 2 else cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    out = []
    for rect in _plates(gray):
        d = decode(gray, rect, max_err=max_err)
        if d is not None:
            out.append(d)
    return out
