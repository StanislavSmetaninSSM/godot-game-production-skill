"""Local acting cannot be inferred from a moving skeleton or FPS counter."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))


class Details(unittest.TestCase):
    def setUp(self):
        from detail_motion_2d import assess
        self.check = assess
        self.plan = dict(ticks=7, moves=[["tip", 0, 6, -3, .5, 6], ["bend", 0, 3, .6, .2, 3]],
                         blinks=[["lid", "iris", 0, 6, .4]], bounds=[["seam", 1, 5, 0, 1]])
        self.rows = [dict(tick=i, root=[100*i, 10], tip=10-i*.5, bend=i*.2, seam=1,
                          lid=x, iris=int(x > 0)) for i, x in enumerate([1,.6,.3,0,.3,.6,1])]

    def test_valid_inclusive(self):
        self.assertEqual([], self.check(self.plan, self.rows)["issues"])

    def test_global_motion_cannot_hide_rigid_detail(self):
        for key in ("tip", "bend"):
            rows = [dict(row, **{key: 0}) for row in self.rows]
            self.assertTrue(self.check(self.plan, rows)["issues"])

    def test_one_step_wrong_direction_and_too_few_samples(self):
        for values in ([10]*6+[7], range(10,17), [10,9,9,8,8,7,7]):
            rows = [dict(row, tip=x) for row, x in zip(self.rows, values)]
            plan = deepcopy(self.plan)
            plan["moves"][0][4] = 3
            self.assertTrue(self.check(plan, rows)["issues"])

    def test_both_lids_and_no_residual_ink(self):
        for i, key, value in [(2,"lid",.6),(4,"lid",1),(3,"lid",.2),(3,"iris",1),
                              (1,"lid",1.01),(3,"seam",1.01),(6,"lid",.6),(6,"iris",0)]:
            rows = deepcopy(self.rows)
            rows[i][key] = value
            self.assertTrue(self.check(self.plan, rows)["issues"])

    def test_missing_channel_locates_first_missing_tick(self):
        del self.rows[4]["tip"]
        with self.assertRaisesRegex(ValueError, "tip.*4"):
            self.check(self.plan, self.rows)

    def test_offscreen_glance_and_independent_return(self):
        rows = [dict(tick=i, eye_x=v, ring=d) for i,(v,d) in enumerate(zip(
            [0,.1,.4,.9,1,.8,.4,.15,0], [0,0,0,.1,.3,.6,.9,1,1]))]
        plan = dict(ticks=9, moves=[["eye_x",0,4,.9,.5,3], ["eye_x",4,8,-.9,.5,3],
                                    ["ring",2,7,.9,.4,4]], blinks=[], bounds=[])
        self.assertFalse(self.check(plan, rows)["issues"])
        for row in rows[4:]:
            row["eye_x"] = 1
        self.assertEqual([plan["moves"][1]], self.check(plan, rows)["issues"])

    def test_invalid_input_fails_closed(self):
        for key, value in [("tick",1),("tick",False),("bend",None),("tip",float("nan")),
                           ("tip",True),("iris","0")]:
            rows = deepcopy(self.rows)
            rows[0][key] = value
            with self.assertRaises(ValueError):
                self.check(self.plan, rows)
        with self.assertRaises(ValueError):
            self.check(self.plan, self.rows[:-1])
        for patch in [dict(extra=[]), dict(moves=[],blinks=[],bounds=[]),
                      dict(blinks=[["eye","iris",0,7,.4]]), dict(bounds=[["x",2,1,0,1]]),
                      dict(moves=[["tip",0,6,3,.4,7]]), dict(ticks=7.)]:
            with self.assertRaises(ValueError):
                self.check(dict(self.plan, **patch), self.rows)
