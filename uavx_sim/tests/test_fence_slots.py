"""Mule contact slots under the organisers' 30 Nov geofence (forest + corridor + GCS apron)."""

import unittest

from helpers import C

RECTS = [(-600.0, 500.0, -500.0, 500.0), (-630.0, -600.0, -21.0, 21.0)]
GCS = (-615.0, 0.0, 2.0)
PADS = (-606.0, -15.0, 6.0)


def inside(x, y, m=3.0):
    return any(a + m <= x <= b - m and c + m <= y <= d - m for a, b, c, d in RECTS)


class FenceSlots(unittest.TestCase):
    def slots(self, r_comm, r_safe=20.0):
        return C._fence_slots(r_comm, r_safe, GCS, PADS, 8, RECTS)

    def test_slots_inside_the_fence_mirrored_and_in_reach(self):
        for r in (30.0, 40.0, 50.0, 100.0, 150.0):
            (a, b), alt = self.slots(r)
            self.assertEqual((a[0], a[1]), (b[0], -b[1]))
            for x, y in (a, b):
                self.assertTrue(inside(x, y), (r, x, y))
                d = ((x - GCS[0]) ** 2 + (y - GCS[1]) ** 2 + (alt - GCS[2]) ** 2) ** 0.5
                self.assertLessEqual(d, 0.9 * r + 1e-6, (r, x, y, d))

    def test_corridor_slots_clear_the_pads_by_r_safe(self):
        for r in (40.0, 50.0, 100.0):
            (a, _), _ = self.slots(r)
            self.assertGreater(a[0], -600.0)              # out in the corridor, not over the apron
            used = [(PADS[0] - (k // 6) * PADS[2], PADS[1] + (k % 6) * PADS[2]) for k in range(8)]
            clear = min(((a[0] - x) ** 2 + (abs(a[1]) - abs(y)) ** 2) ** 0.5 for x, y in used)
            self.assertGreaterEqual(clear, 22.0 - 1e-6)

    def test_more_radio_moves_the_slots_toward_the_forest(self):
        xs = [self.slots(r)[0][0][0] for r in (40.0, 100.0, 150.0)]
        self.assertEqual(xs, sorted(xs))

    def test_short_radio_falls_back_to_the_apron(self):
        (a, _), _ = self.slots(30.0)
        self.assertLess(a[0], -600.0)                     # the case that turns on APRON_FINAL_ONLY


if __name__ == "__main__":
    unittest.main()
