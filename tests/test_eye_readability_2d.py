"""A visible iris can still hide a pupil. Never pool evidence across the eyes."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))


class Readability(unittest.TestCase):
    def setUp(self):
        from eye_readability_2d import assess
        self.run_check = assess
        self.plan = dict(ticks=6, near=[[0, 5]], far=[[1, 4]], min_pixels=2,
                         open_level=.9, min_height_ratio=.7, max_spacing_step=2,
                         max_error_deg=15, tracking=[[1, 4]])
        self.rows = []
        for i in range(6):
            eye = dict(center=[0, 1], height=8, lid=1, pixels=3, ink=12,
                       target=[10, -3], offset=[1, -.3])
            far = dict(eye, center=[16, 1], height=6) if 1 <= i <= 4 else None
            self.rows.append(dict(tick=i, near=eye, far=far))

    def test_profile_and_valid_turn(self):
        self.assertEqual(self.run_check(self.plan, self.rows)["issues"], [])

    def test_no_zero_aperture_on_open_profile(self):
        self.rows[0]["near"]["height"] = 0
        with self.assertRaises(ValueError):
            self.run_check(self.plan, self.rows)

    def test_no_unmeasured_tracking_eye(self):
        self.rows[2]["far"].update(lid=0, height=0, pixels=0, ink=0)
        with self.assertRaises(ValueError):
            self.run_check(dict(self.plan, tracking=[[2, 2]]), self.rows)

    def test_one_bad_draw_per_eye(self):
        for key, value, rule in [("center", [20,1], "spacing"), ("pixels", 1, "pupil"),
                                 ("height", 4, "height"), ("offset", [1,.5], "aim"),
                                 ("offset", [0,0], "aim")]:
            for eye in ("near","far"):
                rows = copy.deepcopy(self.rows)
                rows[2][eye][key] = value
                issues = self.run_check(self.plan, rows)["issues"]
                self.assertIn(rule, [x["rule"] for x in issues])

    def test_closed_eye_and_reopening(self):
        eye = self.rows[2]["far"]
        eye.update(lid=0, height=0, pixels=0, ink=0)
        self.assertFalse(self.run_check(self.plan, self.rows)["issues"])
        eye["ink"] = 1
        self.assertEqual(self.run_check(self.plan, self.rows)["issues"][0]["rule"], "residue")
        eye.update(lid=.9, height=6)
        self.assertTrue(self.run_check(self.plan, self.rows)["issues"])

    def test_coverage(self):
        for index,key,value in [(1,"far",None),(0,"far",self.rows[2]["far"]),
                                (0,"tick",False),(4,"tick",3)]:
            rows = copy.deepcopy(self.rows)
            rows[index][key] = value
            with self.assertRaises(ValueError):
                self.run_check(self.plan, rows)
        for change in [dict(bad=[]),dict(near=[[0,6]]),dict(tracking=[]),dict(min_pixels=0),
                       dict(near=[[0,3],[2,5]]),dict(far=[]),dict(ticks=5)]:
            with self.assertRaises(ValueError):
                self.run_check(dict(self.plan, **change), self.rows)

    def test_invalid_measurements_and_missing_visible_pair(self):
        for key, value in [("height",float("nan")),("pixels",False),("center",[1]),
                           ("lid",2),("offset",[float("inf"),0]),("target",[0,0])]:
            rows = copy.deepcopy(self.rows)
            rows[2]["near"][key] = value
            with self.assertRaises(ValueError):
                self.run_check(self.plan, rows)
        for row in self.rows[1:5]:
            row["far"].update(lid=0, height=0, pixels=0, ink=0)
        with self.assertRaises(ValueError):
            self.run_check(self.plan, self.rows)
