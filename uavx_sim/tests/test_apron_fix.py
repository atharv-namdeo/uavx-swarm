"""The apron under the organisers' 30 Nov geofence is a 30 x 42 m dead end (APRON_FIX, docs/SWARM_FINAL.md):
a UAV that has just taken off keeps the apron until it is well clear, and an owner stalled at its layer next
to a UAV pinned against the fence loses the clearance for a while (baseline seed 77 at R_COMM 100)."""

import unittest

from helpers import A, quiet_sim, override
from uavx import gcs as G

APRON = dict(APRON_CONTROL=True, PADS=(-606.0, -15.0, 6.0), PADS_PER_ROW=6, PAD_LIST=None, R_SAFE=20.0,
             GCS_POS=(-615.0, 0.0, 2.0),
             FENCE_RECTS=[(-600.0, 500.0, -500.0, 500.0), (-630.0, -600.0, -21.0, 21.0)],
             GEOFENCE=(-630.0, 500.0, -500.0, 500.0), APRON_STALL_S=15.0, APRON_BAR_S=30.0)


def _stalled(sim):
    """UAV2 cleared to land, at its layer 3.5 m from its pad; UAV1 pinned against the apron fence 22 m away."""
    u7, u8 = sim.uav(2), sim.uav(1)
    px, py, _ = A.pad_position(2)
    u7.status, u7.task, u7.pos = A.RTH, (A.HOME, None, None), [px + 3.2, py + 1.4, u7.cruise_alt]
    u8.status, u8.task, u8.pos = A.ACTIVE, (A.SEARCH, None, None), [-624.0, -13.0, u7.cruise_alt + 0.8]
    sim.apron_owner = 2
    return u7, u8


class StalledOwner(unittest.TestCase):
    def test_stalled_owner_loses_the_clearance_for_a_while(self):
        with override(APRON_FIX=True, **APRON):
            sim = quiet_sim(scenario=False, gcs_cls=G.SearchStation)
            _stalled(sim)
            for t in range(0, 20):
                sim._apron(float(t))
            self.assertNotEqual(sim.apron_owner, 2)
            self.assertIn("revoke", [g[2] for g in sim.apron_grants])
            sim._apron(30.0)
            self.assertNotEqual(sim.apron_owner, 2)       # barred for APRON_BAR_S

    def test_without_the_fix_it_keeps_the_clearance(self):
        with override(APRON_FIX=False, **APRON):
            sim = quiet_sim(scenario=False, gcs_cls=G.SearchStation)
            _stalled(sim)
            for t in range(0, 20):
                sim._apron(float(t))
            self.assertEqual(sim.apron_owner, 2)

    def test_an_owner_making_progress_keeps_it(self):
        with override(APRON_FIX=True, **APRON):
            sim = quiet_sim(scenario=False, gcs_cls=G.SearchStation)
            u7, _ = _stalled(sim)
            for t in range(0, 20):
                u7.pos[2] -= 1.5                           # descending onto its pad
                sim._apron(float(t))
            self.assertEqual(sim.apron_owner, 2)


class LauncherKeepsTheApron(unittest.TestCase):
    """UAVX_APRONFIX=2 only (measured, not the default: it shifts every launch slightly, docs/SWARM_FINAL.md)."""
    def _launched(self, fix):
        with override(APRON_FIX=fix, APRON_HOLD_OUT=fix, **APRON):
            sim = quiet_sim(scenario=False, gcs_cls=G.SearchStation)
            u8 = sim.uav(1)
            px, py, _ = A.pad_position(1)
            u8.status, u8.task, u8.pos = A.ACTIVE, (A.SEARCH, None, None), [px + 45.0, py, u8.cruise_alt]
            sim.apron_owner = 1
            sim._apron(0.0)
            return sim.apron_owner

    def test_launcher_45_m_out_still_holds_the_apron(self):
        self.assertEqual(self._launched(True), 1)

    def test_without_the_fix_it_is_released_at_35_m(self):
        self.assertNotEqual(self._launched(False), 1)


if __name__ == "__main__":
    unittest.main()


class ShortRadioFinalOnly(unittest.TestCase):
    """R_COMM < 32 m (APRON_FINAL_ONLY): the UAV cleared to land must be able to START its descent over its pad
    while others hold ~60 m away on lower layers (R_COMM 30 baseline seed 50: it hovered 225 s, then battery-landed)."""

    def test_owner_over_its_pad_at_its_layer_can_descend(self):
        with override(APRON_FINAL_ONLY=True, **APRON):
            sim = quiet_sim(scenario=False, gcs_cls=G.SearchStation)
            own, hold = sim.uav(2), sim.uav(1)
            px, py, _ = A.pad_position(2)
            own.status, own.task, own.pos, own.vdir = A.RTH, (A.HOME, None, None), [px, py, own.cruise_alt], -5.0
            hold.status, hold.task, hold.pos = A.RTH, (A.HOME, None, None), [px + 18.0, py - 56.0, own.cruise_alt - 4.6]
            sim.apron_owner = 2
            sim._collision_avoidance()
            self.assertFalse(own.hold_vertical)

    def test_owner_still_approaching_yields(self):
        with override(APRON_FINAL_ONLY=True, **APRON):
            sim = quiet_sim(scenario=False, gcs_cls=G.SearchStation)
            own, other = sim.uav(2), sim.uav(1)
            px, py, _ = A.pad_position(2)
            own.status, own.task, own.pos = A.RTH, (A.HOME, None, None), [px + 30.0, py, own.cruise_alt]
            other.status, other.task, other.pos = A.ACTIVE, (A.SEARCH, None, None), [px + 15.0, py, own.cruise_alt - 0.8]
            sim.apron_owner = 2
            sim._collision_avoidance()
            self.assertNotEqual(own.avoid, (0.0, 0.0))       # 15 m away and not over its pad: no right of way
