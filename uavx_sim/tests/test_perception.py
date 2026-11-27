"""ArUco detection and geolocation: frame conventions, accuracy, validation."""

import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from perception import geo, synth       # noqa: E402


def clean_frame(cam, pose, marker_id, centre, yaw, seed=0):
    return synth.render(cam, pose, marker_id, centre, yaw, np.random.default_rng(seed), noise=1.0)


class Conventions(unittest.TestCase):
    """Checked by hand geometry, independently of the renderer."""

    def setUp(self):
        self.cam = geo.Camera()
        self.pose = geo.Pose(t=0.0, pos=(0.0, 0.0, -20.0), yaw=0.0)

    def uv(self, pose, p):
        a, d = geo.project(self.cam, pose, np.array([p], float))
        return a[0], d[0]

    def test_point_ahead_is_in_the_upper_half(self):
        (u, v), d = self.uv(self.pose, (10, 0, 0))            # 10 m north, heading north
        self.assertLess(v, self.cam.cy)
        self.assertAlmostEqual(u, self.cam.cx, places=3)
        self.assertGreater(d, 0)

    def test_point_to_the_right_is_in_the_right_half(self):
        (u, v), _ = self.uv(self.pose, (0, 10, 0))            # 10 m east, heading north
        self.assertGreater(u, self.cam.cx)
        self.assertAlmostEqual(v, self.cam.cy, places=3)

    def test_heading_rotates_the_image(self):
        east = geo.Pose(t=0.0, pos=(0.0, 0.0, -20.0), yaw=math.pi / 2)
        (u, v), _ = self.uv(east, (0, 10, 0))                  # east is now ahead
        self.assertLess(v, self.cam.cy)

    def test_footprint_matches_the_organisers_table(self):
        across, _ = self.cam.footprint_m(20.0)
        self.assertAlmostEqual(across, 62.0, delta=1.0)        # manual section 9: 62 m at 20 m
        across, _ = self.cam.footprint_m(15.0)
        self.assertAlmostEqual(across, 47.0, delta=1.0)

    def test_pixel_ground_round_trip(self):
        g = geo.pixel_to_ground(self.cam, self.pose, (420.0, 190.0), 0.0)
        uv, _ = geo.project(self.cam, self.pose, np.array([g]))
        np.testing.assert_allclose(uv[0], (420.0, 190.0), atol=1e-6)


class Detection(unittest.TestCase):
    def setUp(self):
        self.cam = geo.Camera()
        self.loc = geo.ArucoGeolocator(self.cam)

    def test_marker_found_and_located_with_a_perfect_pose(self):
        pose = geo.Pose(t=1.0, pos=(0.0, 0.0, -20.0), yaw=0.4)
        centre = np.array([6.0, -4.0, 0.0])
        dets = self.loc.process(clean_frame(self.cam, pose, 7, centre, 0.3), pose)
        self.assertEqual([d.marker_id for d in dets], [7])
        d = dets[0]
        self.assertTrue(d.valid, d.flags)
        self.assertLess(math.hypot(d.pos_pnp[0] - centre[0], d.pos_pnp[1] - centre[1]), 0.3)
        self.assertLess(math.hypot(d.pos_ray[0] - centre[0], d.pos_ray[1] - centre[1]), 0.3)
        self.assertLess(d.reproj_px, 1.0)
        _, cam_centre = geo.camera_pose(self.cam, pose)
        self.assertAlmostEqual(d.range_m, float(np.linalg.norm(centre - cam_centre)), delta=1.0)   # slant range, within ~5 % (corner-position bias)
        self.assertGreater(len(d.jpeg), 500)

    def test_marker_orientation_is_recovered(self):
        pose = geo.Pose(t=0.0, pos=(0.0, 0.0, -20.0), yaw=0.0)
        for yaw in (-2.0, -0.5, 0.0, 1.0, 2.5):
            d = self.loc.process(clean_frame(self.cam, pose, 3, np.array([2.0, 3.0, 0.0]), yaw), pose)[0]
            diff = math.atan2(math.sin(d.yaw - yaw), math.cos(d.yaw - yaw))
            self.assertLess(abs(diff), math.radians(3), (yaw, d.yaw))

    def test_empty_frame_gives_no_detection(self):
        pose = geo.Pose(t=0.0, pos=(0.0, 0.0, -20.0))
        img = synth.render(self.cam, pose, None, (0, 0, 0), 0.0, np.random.default_rng(1))
        self.assertEqual(self.loc.process(img, pose), [])

    def test_id_outside_the_ten_targets_is_flagged_invalid(self):
        pose = geo.Pose(t=0.0, pos=(0.0, 0.0, -20.0))
        d = self.loc.process(clean_frame(self.cam, pose, 23, np.array([0.0, 0.0, 0.0]), 0.0), pose)[0]
        self.assertFalse(d.valid)
        self.assertIn("invalid_id", d.flags)

    def test_a_wrong_pose_is_caught_by_the_pnp_ray_cross_check(self):
        """If the telemetry height is badly wrong, PnP range and the ground ray disagree."""
        pose = geo.Pose(t=0.0, pos=(0.0, 0.0, -20.0))
        img = clean_frame(self.cam, pose, 2, np.array([8.0, 6.0, 0.0]), 0.0)
        bad = geo.Pose(t=0.0, pos=(0.0, 0.0, -35.0))           # believes it is much higher
        d = self.loc.process(img, bad)[0]
        self.assertFalse(d.valid)
        self.assertIn("pnp_ray_mismatch", d.flags)


class Tracker(unittest.TestCase):
    def det(self, i, x, y):
        return geo.Detection(i, 0.0, (x, y, 0.0), (x, y, 0.0), 0.0, 25.0, 0.1, 20.0, True)

    def test_median_fusion_and_consistency(self):
        tr = geo.MarkerTracker()
        for x in (10.0, 10.4, 9.8):
            est = tr.add(self.det(4, x, 5.0))
        self.assertTrue(est["consistent"])
        self.assertAlmostEqual(est["pos"][0], 10.0, delta=0.5)
        tr.add(self.det(4, 40.0, 5.0))                          # a jump
        self.assertFalse(tr.estimate(4)["consistent"])

    def test_invalid_detections_are_counted_not_used(self):
        tr = geo.MarkerTracker()
        bad = self.det(5, 0.0, 0.0)
        bad.valid = False
        self.assertIsNone(tr.add(bad))
        self.assertEqual(tr.rejected[5], 1)


if __name__ == "__main__":
    unittest.main()
