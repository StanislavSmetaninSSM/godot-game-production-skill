"""Action-specific checks use measured sites on both participants."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production/scripts"))
try:
    import numpy as np
except ImportError:
    np = None
if np is not None:
    from strike_motion import exchange, profile


@unittest.skipIf(np is None, "NumPy required")
class StrikeMotion(unittest.TestCase):
    def setUp(self):
        self.ticks = list(range(11, 17))
        self.window = dict(first=11, count=6)
        self.base = np.zeros((6, 3))
        self.options = dict(self.window, fps=10, impact=14,
                            blade=self.x([0, 1, 3, 5, 5, 4]),
                            target=self.x([6, 6, 6, 5, 6, 7]), normal=[-1, 0, 0],
                            body=self.x([0, .1, .2, .3, .3, .1]), drive=[1, 0, 0],
                            plant=self.base, min_drive=.2, max_slip=.01,
                            min_close=15, min_fraction=.7, min_open=2.5)

    def x(self, values):
        a = self.base.copy()
        a[:, 0] = values
        return a

    def test_profile_reports_both_ends_and_respects_intended_side(self):
        shoulder = self.x([-1]*6)
        wrist = -shoulder
        elbow = self.base.copy()
        elbow[:, 1] = [.4, -.2, -.3, -.2, .2, .3]
        def check(axis):
            return profile(self.ticks, **self.window, shoulder=shoulder,
                           elbow=elbow, wrist=wrist, axis=axis, max_offset=.1)
        result = check([0, 2, 0])
        self.assertFalse(result["clear"])
        self.assertEqual(result["offset"]["spans"], [(11, 11), (15, 16)])
        self.assertEqual(check([0, -1, 0])["offset"]["spans"], [(12, 14)])
        elbow[:, 1] = -.1
        self.assertTrue(check([0, 1, 0])["clear"])
        elbow[3] = shoulder[3]
        with self.assertRaises(ValueError):
            check([0, 1, 0])

    def check(self, **changes):
        return exchange(self.ticks, **(self.options | changes))

    def test_relative_contact_and_separation(self):
        r = self.check(normal=[-4, 0, 0])
        self.assertTrue(r["clear"])
        self.assertAlmostEqual(r["closing"], 30)
        self.assertEqual(r["peak_tick"], 14)
        self.assertAlmostEqual(r["opening"], 3)
        self.assertAlmostEqual(r["transfer"], .3)
        self.assertEqual(self.check(target=self.base)["issues"], ["opening"])
        # The same drift of both parties in inertial space cancels.
        shift = self.x(np.arange(6))
        r = self.check(blade=self.options["blade"]+shift, target=self.options["target"]+shift)
        self.assertAlmostEqual(r["closing"], 30)

    def test_prebraking_and_stall_even_with_an_impact_event(self):
        r = self.check(blade=self.x([0, 2, 4.99, 5, 5, 4]))
        self.assertEqual(r["issues"], ["closing", "retention"])
        self.assertEqual(r["peak_tick"], 13)
        self.assertIn("closing", self.check(normal=[0, 1, 0])["issues"])
        self.assertIn("closing", self.check(target=self.options["blade"])["issues"])
        self.assertIn("closing", self.check(normal=[1, 0, 0])["issues"])

    def test_target_recoil_cannot_substitute_for_weapon_recovery(self):
        hold = self.x([0, 1, 3, 5, 5, 5])
        r = self.check(blade=hold, min_open=1, min_withdrawal=.5)
        self.assertEqual(r["opening"], 2)
        self.assertEqual(r["target_departure"], 2)
        self.assertEqual(r["withdrawal"], 0)
        self.assertEqual(r["issues"], ["withdrawal"])
        self.assertTrue(self.check(min_withdrawal=.5)["clear"])
        with self.assertRaises(ValueError):
            self.check(min_withdrawal=-1)

    def test_stance_is_independent_of_sword_speed(self):
        plant = self.x([0, .005, .009, .015, .015, 0])
        r = self.check(body=self.base, plant=plant)
        self.assertEqual(r["issues"], ["transfer", "slip"])
        self.assertEqual(r["slip_tick"], 14)

    def test_plant_handoff_is_declared_and_must_cover_impact(self):
        step = self.x([-1, 0, 0, 0, 0, 1])
        self.assertIn("slip", self.check(plant=step)["issues"])
        self.assertTrue(self.check(plant=step, stance=(12, 15))["clear"])
        step[4, 1] = .2
        self.assertEqual(self.check(plant=step, stance=(12, 15))["slip_tick"], 15)
        for interval in [(10, 15), (11, 13), (14, 14), (14, 17), (12, 14.0), ()]:
            with self.assertRaises(ValueError):
                self.check(stance=interval)

    def test_refuses_partial_invalid_or_unbracketed_observations(self):
        for bad in [dict(impact=12), dict(impact=16), dict(impact=13.1), dict(impact=True),
                    dict(fps=0), dict(count=5), dict(normal=[0]*3), dict(drive=[1, 0]),
                    dict(min_fraction=1.1), dict(min_close=0), dict(max_slip=-1),
                    dict(plant=np.ma.masked_all((6, 3))), dict(body=self.base[:-1]),
                    dict(target=self.base+np.nan), dict(plant=self.base.astype(bool))]:
            with self.subTest(keys=list(bad)), self.assertRaises(ValueError):
                self.check(**bad)
        self.ticks[1] = 11
        with self.assertRaises(ValueError):
            self.check()
