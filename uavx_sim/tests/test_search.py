"""Stage 2 search: lane geometry, onboard detection, reporting over the mesh."""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "controllers", "swarm_supervisor"))

from uavx import agent as A            # noqa: E402
from uavx import config as C           # noqa: E402
from uavx.sim import SwarmSim          # noqa: E402


class LaneGeometry(unittest.TestCase):
    def test_lanes_tile_the_area_and_stay_inside_the_fence(self):
        xmin, xmax, ymin, ymax = C.GEOFENCE
        for n in (1, 3, 5):
            xs = []
            for lane in range(n):
                wps = A.lane_waypoints(lane, n, 30.0)
                for x, y in wps:
                    self.assertTrue(xmin <= x <= xmax and ymin <= y <= ymax)
                xs += sorted({round(x, 6) for x, _ in wps})
            self.assertEqual(len(xs), len(set(xs)), "passes of different lanes must not coincide")

    def test_pass_spacing_is_no_wider_than_the_camera_footprint(self):
        alt = 30.0
        footprint = 2 * alt * math.tan(math.radians(C.CAMERA_HFOV_DEG) / 2)
        xs = sorted({round(x, 6) for x, _ in A.lane_waypoints(0, 5, alt)})
        for a, b in zip(xs, xs[1:]):
            self.assertLessEqual(b - a, footprint + 1e-6)


class ArmGeometry(unittest.TestCase):
    """The connected wiper chain (agent.arm_target)."""

    def test_sector_is_valid_and_inside_a_circle(self):
        a0, a1 = A.arm_sector()
        self.assertLess(a0, a1)
        self.assertLessEqual(a1 - a0, 2 * math.pi + 1e-9)

    def test_neighbouring_ranks_stay_inside_radio_range(self):
        n = 5
        for t in range(0, int(3 * A.arm_period(n)), 7):
            pts = [A.arm_target(r, n, float(t)) for r in range(n)]
            gx, gy, _ = C.GCS_POS
            self.assertLessEqual(math.hypot(pts[0][0] - gx, pts[0][1] - gy), C.COMM_RANGE)
            for a, b in zip(pts, pts[1:]):
                self.assertLessEqual(math.hypot(a[0] - b[0], a[1] - b[1]), C.ARM_SPACING_MAX + 1.0)

    def test_ranks_never_collapse_onto_each_other_or_leave_the_fence(self):
        xmin, xmax, ymin, ymax = C.GEOFENCE
        n = 5
        for t in range(0, int(3 * A.arm_period(n)), 7):
            pts = [A.arm_target(r, n, float(t)) for r in range(n)]
            for x, y in pts:
                self.assertTrue(xmin <= x <= xmax and ymin <= y <= ymax)
            for i in range(n):
                for j in range(i + 1, n):
                    self.assertGreaterEqual(math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]),
                                            C.ARM_MIN_SPACING - 1e-6)

    def test_period_does_not_depend_on_the_current_chain_length(self):
        """A UAV loss must not make the whole arm jump to a different angle."""
        for t in (10.0, 100.0, 333.0):
            gx, gy, _ = C.GCS_POS
            a = A.arm_target(0, 5, t)
            b = A.arm_target(0, 3, t)
            ang = lambda p: math.atan2(p[1] - gy, p[0] - gx)     # only the radius may compress
            self.assertAlmostEqual(ang(a), ang(b), places=3)


class SearchRun(unittest.TestCase):
    def setUp(self):
        keys = ("SEARCH", "HIDDEN_TARGETS", "SEARCH_DURATION", "GEOFENCE", "GCS_POS", "FENCE_MARGIN",
                "BASE_ALT", "ALT_STEP", "SEARCH_AREA")
        self._saved = {k: getattr(C, k) for k in keys}
        C.SEARCH = True
        C.SEARCH_DURATION = 600.0
        C.GEOFENCE, C.GCS_POS, C.FENCE_MARGIN = (-250.0, 250.0, -250.0, 250.0), (0.0, -235.0, 8.0), 15.0
        C.SEARCH_AREA = C.GEOFENCE
        C.BASE_ALT, C.ALT_STEP = 30.0, 6.0          # below MAX_DETECT_ALT
        # one target already there, one that appears at t=100 s
        C.HIDDEN_TARGETS = [("T1", 60.0, -150.0, 1, 0.0), ("T2", -70.0, -100.0, 1, 100.0)]

    def tearDown(self):
        for k, v in self._saved.items():
            setattr(C, k, v)

    def run_sim(self, seconds):
        sim = SwarmSim(scenario=False, log=lambda m: None)
        while sim.t < seconds and not sim.done:
            sim.step()
        return sim

    def test_gcs_starts_with_no_sites(self):
        sim = SwarmSim(scenario=False, log=lambda m: None)
        self.assertEqual(sim.gcs.pois, {})

    def test_targets_are_found_and_reported_through_the_mesh(self):
        sim = self.run_sim(560.0)
        res = sim.results()["search"]
        self.assertEqual(res["reported"], 2, res)
        self.assertIsNotNone(sim.search["T2"]["t_detect"])
        self.assertGreaterEqual(sim.search["T2"]["t_detect"], 100.0, "cannot detect before it spawns")
        self.assertEqual(sim.gcs.det_rx >= 2, True)
        self.assertFalse(sim.information_flow()["bypass"])

    def test_detection_error_is_bounded(self):
        sim = self.run_sim(560.0)
        for row in sim.results()["search"]["targets_detail"].values():
            if row["geolocation_error_m"] is not None:
                self.assertLess(row["geolocation_error_m"], 6 * C.GEO_ERR_M)

    def test_uav_stops_resending_once_the_gcs_confirms(self):
        sim = self.run_sim(560.0)
        for u in sim.uavs:
            for pid in u.det:
                if pid in sim.gcs.detections:
                    self.assertIn(pid, u.det_acked)


if __name__ == "__main__":
    unittest.main()
