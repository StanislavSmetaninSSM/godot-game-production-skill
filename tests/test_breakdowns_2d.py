"""Motion between drawings needs local progress as well as correct contact."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))


class Breakdowns(unittest.TestCase):
    def setUp(self):
        from breakdowns_2d import assess
        self.check = assess
        self.plan = dict(ticks=6, tolerance=2, max_delta=8,
                         body=["root", "neck"], size=100,
                         spans=[["wrist", 0, 5, 5, 1], ["elbow", 0, 5, 3, 2]],
                         plants=[["foot", 0, 5, 0, 30]],
                         steps=[["toe", 0, 5, 4, 4]],
                         contact=["palm", "light", 1, 4])
        self.rows = [dict(tick=i, root=[i, 0], neck=[i, -100], wrist=[i*3, 9],
                          elbow=[2*i, 10], foot=[0, 30], toe=[i, 30-min(i,5-i)*2],
                          palm=[2*i, 2], light=[2*i, 2 if 1 <= i <= 4 else -4])
                     for i in range(6)]

    def test_valid_and_boundaries(self):
        self.assertFalse(self.check(self.plan, self.rows)["issues"])

    def test_inclusive_limits_after_normalization(self):
        for i, row in enumerate(self.rows):
            row["wrist"] = [49+3*i, -80]
            row["elbow"] = [49+1.25*i, -80]
        self.plan.update(max_delta=2, spans=[["wrist", 0, 4, 8, 0], ["elbow", 0, 4, 1, 0]])
        self.assertFalse(self.check(self.plan, self.rows)["issues"])
        self.rows[4]["wrist"][0] += .0001
        self.assertTrue(self.check(self.plan, self.rows)["issues"])

    def test_unknown_plan_field_cannot_hide_lost_foot(self):
        self.plan["plant"] = self.plan.pop("plants")
        self.rows[3]["foot"] = [60, 30]
        with self.assertRaises(ValueError):
            self.check(self.plan, self.rows)

    def test_translated_actor_jitter_moving_prop_and_rotation(self):
        for i, r in enumerate(self.rows):
            r.update(wrist=[i+10+.1*(i%2), 0])
        self.assertTrue(self.check(self.plan, self.rows)["issues"])
        for i, r in enumerate(self.rows):
            r.update(neck=[i+100, 0], wrist=[i, 10])
        self.assertTrue(self.check(self.plan, self.rows)["issues"])

    def test_frozen_section_jump_foot_glide_and_contact(self):
        for key, value in [("foot", [5,30]), ("wrist",[54,8]), ("light",[10,30])]:
            rows = deepcopy(self.rows)
            rows[2][key] = value
            self.assertTrue(self.check(self.plan, rows)["issues"])
        for r in self.rows:
            r["toe"][1] = 30
        self.assertTrue(self.check(self.plan, self.rows)["issues"])
        self.plan["steps"] = []
        for i in (1, 2, 3):
            self.rows[i]["wrist"] = [i, 9]
        self.assertTrue(self.check(self.plan, self.rows)["issues"])

    def test_incomplete_and_nonfinite(self):
        for rows in [self.rows[1:], self.rows[::-1], [dict(self.rows[0], wrist=None)]+self.rows[1:],
                     [dict(self.rows[0], wrist=[True, 0])]+self.rows[1:],
                     [dict(self.rows[0], elbow=[float("nan"), 0])]+self.rows[1:]]:
            with self.assertRaises(ValueError):
                self.check(self.plan, rows)
        for fields in [dict(ticks=True), dict(spans=[]), dict(steps=[["toe",0,6,2,2]]),
                       dict(max_delta=-2), dict(contact=["palm","light",1,1])]:
            with self.assertRaises(ValueError):
                self.check(dict(self.plan, **fields), self.rows)
