"""One-off patch: search area vs flight fence, rectangular footprint, detection curve,
random target layouts. (Kept for reference; already applied.)"""
import os

U = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "controllers", "swarm_supervisor", "uavx")


def edit(name, pairs):
    p = os.path.join(U, name)
    s = open(p).read()
    for old, new in pairs:
        if old not in s:
            raise SystemExit(f"{name}: pattern not found:\n{old[:120]}")
        s = s.replace(old, new, 1)
    open(p, "w").write(s)


edit("config.py", [
    ("FENCE_MARGIN = 30.0         # targets are kept this far inside the fence\n",
     "FENCE_MARGIN = 30.0         # targets are kept this far inside the fence\n"
     "SEARCH_AREA = GEOFENCE      # the area to be searched; the fence may be larger (apron outside the area)\n"),
    ("HIDDEN_TARGETS = []         #",
     "CAMERA_ASPECT = 0.75        # image height / width (640 x 480)\n"
     "DETECT_CURVE = None         # [(altitude m, detection probability)]; None = DETECT_P up to MAX_DETECT_ALT\n"
     "RANDOM_TARGETS = None       # None, or (count, n_at_start, t_first, t_last): a new random layout per seed\n"
     "HIDDEN_TARGETS = []         #"),
    ("    GEOFENCE = (-250.0, 250.0, -250.0, 250.0)\n    FENCE_MARGIN = 15.0\n",
     "    GEOFENCE = (-250.0, 250.0, -250.0, 250.0)\n    SEARCH_AREA = GEOFENCE\n    FENCE_MARGIN = 15.0\n"),
    ("    _xmin, _xmax, _ymin, _ymax = GEOFENCE\n    _far =",
     "    _xmin, _xmax, _ymin, _ymax = SEARCH_AREA\n    _far ="),
])

edit("agent.py", [
    ("    xmin, xmax, ymin, ymax = C.GEOFENCE\n    m = C.FENCE_MARGIN\n    x0, x1, y0, y1 = xmin + m, xmax - m, ymin + m, ymax - m",
     "    xmin, xmax, ymin, ymax = C.SEARCH_AREA\n    m = C.FENCE_MARGIN\n    x0, x1, y0, y1 = xmin + m, xmax - m, ymin + m, ymax - m"),
    ('    """Distance from the GCS to the fence along direction `ang` (inside the margin)."""\n    xmin, xmax, ymin, ymax = C.GEOFENCE',
     '    """Distance from the GCS to the edge of the search area along direction `ang`\n    (inside the margin). Valid for a GCS inside or on the edge of the area."""\n    xmin, xmax, ymin, ymax = C.SEARCH_AREA'),
    ("    xmin, xmax, ymin, ymax = C.GEOFENCE\n    m = C.FENCE_MARGIN\n    gx, gy, _ = C.GCS_POS\n    far = max(",
     "    xmin, xmax, ymin, ymax = C.SEARCH_AREA\n    m = C.FENCE_MARGIN\n    gx, gy, _ = C.GCS_POS\n    far = max("),
    ("        self.det = {}  ",
     "        self.heading = math.pi / 2           # direction of travel (ENU angle), orients the camera footprint\n        self.det = {}  "),
    ("        moved = math.dist(start, self.pos)\n        self.moving = moved > 0.2 * C.CRUISE_SPEED * dt",
     "        moved = math.dist(start, self.pos)\n"
     "        if math.hypot(self.pos[0] - start[0], self.pos[1] - start[1]) > 1e-3:\n"
     "            self.heading = math.atan2(self.pos[1] - start[1], self.pos[0] - start[0])\n"
     "        self.moving = moved > 0.2 * C.CRUISE_SPEED * dt"),
])

edit("sim.py", [
    ("        xmin, xmax, ymin, ymax = C.GEOFENCE\n        total = int((xmax - xmin) // 10) * int((ymax - ymin) // 10)",
     "        xmin, xmax, ymin, ymax = C.SEARCH_AREA\n        total = int((xmax - xmin) // 10) * int((ymax - ymin) // 10)"),
    ('        self.search = {t[0]: {"x": t[1], "y": t[2], "prio": t[3], "spawn": t[4], "t_detect": None,\n'
     '                              "uav": None, "err": None} for t in C.HIDDEN_TARGETS}',
     '        targets = self._random_targets(seed) if C.RANDOM_TARGETS else C.HIDDEN_TARGETS\n'
     '        self.search = {t[0]: {"x": t[1], "y": t[2], "prio": t[3], "spawn": t[4], "t_detect": None,\n'
     '                              "uav": None, "err": None} for t in targets}'),
    ("    # ------------------------------------------------------------ detection\n    def _detect(self, now, dt):",
     '''    # ------------------------------------------------------------ detection
    @staticmethod
    def _random_targets(seed):
        """A new layout per seed, like `uavsim up` (manual sections 4 and 10): a few
        targets exist at the start, the rest appear one at a time at random times,
        and the last one appears exactly at t_last."""
        n, n0, t_first, t_last = C.RANDOM_TARGETS
        rng = random.Random(seed * 104729 + 7)
        xmin, xmax, ymin, ymax = C.SEARCH_AREA
        m = C.FENCE_MARGIN
        times = [0.0] * n0 + sorted(rng.uniform(t_first, t_last) for _ in range(n - n0 - 1)) + [t_last]
        return [(f"T{i + 1}", rng.uniform(xmin + m, xmax - m), rng.uniform(ymin + m, ymax - m), 1, t)
                for i, t in enumerate(times)]

    @staticmethod
    def detect_probability(alt):
        """Per-run probability of detecting a marker in view at this height: the
        organisers' measured table when C.DETECT_CURVE is set, else a flat DETECT_P
        up to MAX_DETECT_ALT."""
        if C.DETECT_CURVE:
            pts = C.DETECT_CURVE
            if alt <= pts[0][0]:
                return pts[0][1]
            for (a0, p0), (a1, p1) in zip(pts, pts[1:]):
                if alt <= a1:
                    return p0 + (p1 - p0) * (alt - a0) / (a1 - a0)
            return pts[-1][1]
        return C.DETECT_P if alt <= C.MAX_DETECT_ALT else 0.0

    def _detect(self, now, dt):'''),
    ("        xmin, xmax, ymin, ymax = C.GEOFENCE\n        for u in self.uavs:\n            if u.status not in (A.ACTIVE, A.RTH) or u.pos[2] > C.MAX_DETECT_ALT:\n                continue\n            r = u.pos[2] * half",
     "        xmin, xmax, ymin, ymax = C.SEARCH_AREA\n        for u in self.uavs:\n            p_det = self.detect_probability(u.pos[2])\n            if u.status not in (A.ACTIVE, A.RTH) or p_det <= 0.0:\n                continue\n            r = u.pos[2] * half                       # half-width across the track (image width axis)"),
    ('                if math.hypot(u.pos[0] - s["x"], u.pos[1] - s["y"]) > r:\n                    continue\n                if self._drng.random() >= C.DETECT_P:\n                    continue',
     '                # footprint = rectangle aligned with the direction of travel: image width\n'
     '                # (2r) across the track, image height (2r x aspect) along it\n'
     '                dx, dy = s["x"] - u.pos[0], s["y"] - u.pos[1]\n'
     '                ca, sa = math.cos(u.heading), math.sin(u.heading)\n'
     '                along, across = dx * ca + dy * sa, -dx * sa + dy * ca\n'
     '                if abs(across) > r or abs(along) > r * C.CAMERA_ASPECT:\n'
     '                    continue\n'
     '                if self._drng.random() >= p_det:\n'
     '                    continue'),
])
print("patched")
