"""Regression tests for the 29 Nov robustness fixes (docs/SWARM_FINAL.md):
strip merge with several UAVs lost at once, GCS radio-down time, the vertical safety net."""

import unittest

from helpers import A, C, quiet_sim, override
from uavx import gcs as G


def search_sim():
    return quiet_sim(scenario=False, gcs_cls=G.SearchStation)


def _spans_ok(tc, lane_of, n):
    spans = sorted(lane_of.values())
    covered = [k for a, b in spans for k in range(a, b + 1)]
    tc.assertEqual(sorted(covered), list(range(n)), f"spans must tile 0..{n - 1} exactly once: {spans}")


class StripMerge(unittest.TestCase):
    def _gcs(self):
        sim = search_sim()
        g = sim.gcs
        g.n_lanes = 7
        g.lane_of = {u: (u - 1, u - 1) for u in range(1, 8)}
        return g

    def test_two_neighbours_lost_in_one_step_never_overlap(self):
        # merging one lost UAV at a time could jump over the other one and make spans overlap,
        # then a later step found no neighbour and min() of an empty list stopped the GCS
        with override(STABLE_LANES=True, SHADOW_AFTER_S=None, RELIEF_AHEAD=False, SEARCH_SPARES=1):
            for lost in ({1, 2}, {3, 4}, {6, 7}, {2, 3, 4}, {1, 3}):
                g = self._gcs()
                alive = set(range(1, 8)) - lost
                g._update_spans(alive, now=100.0)
                self.assertTrue(all(u in alive for u in g.lane_of), lost)
                _spans_ok(self, g.lane_of, 7)

    def test_single_loss_goes_to_the_narrower_neighbour(self):
        with override(STABLE_LANES=True, SHADOW_AFTER_S=None, RELIEF_AHEAD=False, SEARCH_SPARES=1):
            g = self._gcs()
            g.lane_of[2] = (1, 2)            # UAV2 already holds two strips
            del g.lane_of[3]
            g._update_spans(set(range(1, 8)) - {4}, now=100.0)   # UAV4 (strip 3) lost
            self.assertEqual(g.lane_of[5], (3, 4))                # to UAV5 (narrower), not UAV2
            _spans_ok(self, g.lane_of, 7)


class GcsRadioDown(unittest.TestCase):
    def test_own_radio_down_time_is_not_silence(self):
        with override(DEAF_GUARD=True):
            g = search_sim().gcs
            g.own_radio(10.0, True)
            g.own_radio(40.0, False)
            self.assertAlmostEqual(g._deaf_time(0.0, 100.0), 30.0)
            self.assertAlmostEqual(g._deaf_time(20.0, 100.0), 20.0)
            g.own_radio(90.0, True)                               # down again, still down now
            self.assertAlmostEqual(g._deaf_time(0.0, 100.0), 40.0)
        with override(DEAF_GUARD=False):
            self.assertEqual(g._deaf_time(0.0, 100.0), 0.0)


class VerticalSafetyNet(unittest.TestCase):
    def test_no_descent_onto_a_uav_below_inside_r_safe(self):
        # R_SAFE 16, a UAV 17 m straight above another, descending: it must hold (R_SAFE + 1.5)
        with override(R_SAFE=16.0, VSEP_GUARD=True, AVOID_GUARD_M=1.5):
            sim = quiet_sim(scenario=False)
            lo, hi = sim.uavs[0], sim.uavs[1]
            for u in sim.uavs[2:]:
                u.status = A.READY
            for u, z in ((lo, 12.0), (hi, 29.0)):
                u.status = A.ACTIVE
                u.pos = [100.0, 100.0, z]
            lo.vdir, hi.vdir = 0.0, -5.0
            sim._collision_avoidance()
            self.assertTrue(hi.hold_vertical)
            self.assertFalse(lo.hold_vertical)
            hi.pos[2] = 28.2                                      # inside R_SAFE + 0.5: back off
            sim._collision_avoidance()
            self.assertTrue(hi.back_off)

    def test_no_effect_outside_the_margin(self):
        with override(R_SAFE=16.0, VSEP_GUARD=True, AVOID_GUARD_M=1.5):
            sim = quiet_sim(scenario=False)
            lo, hi = sim.uavs[0], sim.uavs[1]
            for u in sim.uavs[2:]:
                u.status = A.READY
            for u, z in ((lo, 12.0), (hi, 32.0)):                 # 20 m apart > 17.5
                u.status = A.ACTIVE
                u.pos = [100.0, 100.0, z]
            lo.vdir, hi.vdir = 0.0, -5.0
            sim._collision_avoidance()
            self.assertFalse(hi.hold_vertical)


class KeepLanding(unittest.TestCase):
    def test_landing_uav_below_a_failsafe_descent_finishes_landing(self):
        # it must not divert (which from low altitude means climbing to its layer, toward the
        # falling UAV): R_COMM 40, 12 m/s, combined seed 44 crossed at 10.9 m that way
        with override(KEEP_LAND=True):
            sim = search_sim()
            u = sim.uavs[0]
            px, py, pz = A.pad_position(u.id)
            u.status, u.pos = A.RTH, [px + 0.5, py, pz + 3.0]
            u.keepout = [(px + 9.0, py + 6.0, 25.0)]               # falling 11 m away, above
            self.assertEqual(u._keep_clear((px, py, pz)), (px, py, pz))

    def test_low_uav_away_from_its_pad_holds_instead_of_climbing(self):
        with override(KEEP_LAND=True):
            sim = search_sim()
            u = sim.uavs[0]
            px, py, pz = A.pad_position(u.id)
            u.status, u.pos = A.ACTIVE, [px + 40.0, py, 5.0]
            u.keepout = [(px + 45.0, py, 25.0)]
            self.assertEqual(u._keep_clear((px + 46.0, py, 25.0)), (px + 40.0, py, 5.0))

    def test_off_restores_the_old_divert(self):
        with override(KEEP_LAND=False):
            sim = search_sim()
            u = sim.uavs[0]
            px, py, pz = A.pad_position(u.id)
            u.status, u.pos = A.RTH, [px + 0.5, py, pz + 3.0]
            u.keepout = [(px + 9.0, py + 6.0, 25.0)]
            self.assertNotEqual(u._keep_clear((px, py, pz))[:2], (px, py))


if __name__ == "__main__":
    unittest.main()
