import sys
import json
import tempfile
from unittest.mock import patch
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production/scripts"))
from surface_walk import inspect, compare_rates, main


class Surfaces(unittest.TestCase):
    def setUp(self):
        self.plan = dict(count=6, hz=2, tolerance=.01, stops=[["dry",0,2,1,1]],
                         seams=[[2,"dry","lift"]], lift=[3,5,.4])
        self.rows = []
        for i, (x, speed, y) in enumerate([(0,1,0),(.375,.5,0),(.5,0,0),(.5,0,0),(.5,0,.2),(.5,0,.4)]):
            foot = dict(lock=True, heel=[0,y,0,0], toe=[.2,y,0,0])
            self.rows.append(dict(tick=i, x=x, speed=speed, floor=y, kind="dry" if i<=2 else "lift",
                                  hip=y+.85, platform=y, feet=[foot,dict(foot)]))

    def problems(self):
        return {x["rule"] for x in inspect(self.plan, self.rows)["issues"]}

    def test_moving_support(self):
        self.assertFalse(self.problems())

    def test_misleading_final_stop(self):
        self.rows[1]["x"] = .49
        self.assertIn("braking",self.problems())

    def test_only_toe_slips(self):
        self.rows[4]["feet"][0]["toe"] = [.2,.2,.05,0]
        self.assertIn("drift",self.problems())

    def test_underground(self):
        self.rows[2]["feet"][0]["heel"] = [0,0,0,-.08]
        self.assertIn("clearance",self.problems())

    def test_seam(self):
        self.rows[3]["hip"] += .2
        self.assertIn("seam",self.problems())

    def test_false_air(self):
        self.rows[1]["feet"] = [dict(f,lock=False) for f in self.rows[1]["feet"]]
        self.assertIn("air",self.problems())

    def test_missing_evidence(self):
        for bad in [self.rows[:-1], self.rows[::-1]]:
            with self.assertRaises(ValueError):
                inspect(self.plan,bad)
        self.rows[0]["x"]=float("nan")
        with self.assertRaises(ValueError):
            inspect(self.plan,self.rows)

    def test_boot_can_rotate_about_a_fixed_toe(self):
        f = self.rows[1]["feet"][0]
        f.update(pivot=True, heel=[.04,.12,0,.12])
        self.assertFalse(self.problems())
        f["toe"] = [.24,0,0,0]
        self.assertIn("drift", self.problems())

    def test_no_pivot_while_riding(self):
        self.rows[4]["feet"][0]["pivot"] = True
        self.assertIn("platform", self.problems())

    def test_unseated_boot_or_wrong_layer(self):
        self.plan["boot"] = [.01,.02,.06]
        for r in self.rows:
            for f in r["feet"]:
                f["seat"] = [0,.04,1]
        self.assertFalse(self.problems())
        for broken in ([.03,.04,1], [0,.001,1], [0,.12,1], [0,.04,-1]):
            self.rows[1]["feet"][0]["seat"] = broken
            self.assertIn("boot", self.problems())
        del self.rows[1]["feet"][0]["seat"]
        with self.assertRaises(ValueError):
            inspect(self.plan,self.rows)

    def test_claimed_slide_without_brake(self):
        self.rows[1]["slide"] = .375
        self.assertIn("slide", self.problems())

    def test_missing_lift(self):
        for r in self.rows:
            r["platform"] = 0
        self.assertIn("platform", self.problems())

    def test_lift_carries_body(self):
        self.rows[4]["x"] += .25
        self.assertIn("platform", self.problems())
        self.rows[4]["x"] -= .25
        self.rows[5]["hip"] = self.rows[3]["hip"]
        self.assertIn("platform", self.problems())

    def test_unknown_skid_material(self):
        self.plan["skid"] = "unmatched"
        with self.assertRaises(ValueError):
            inspect(self.plan, self.rows)

    def test_alternate_crosses_limit_inside_comparison_tolerance(self):
        self.plan["boot"] = [.01,.02,.06]
        for r in self.rows:
            for f in r["feet"]:
                f["seat"] = [.009999,.04,1]
        with tempfile.TemporaryDirectory() as directory:
            files = [Path(directory)/name for name in ("plan", "baseline", "other")]
            files[0].write_text(json.dumps(self.plan))
            files[1].write_text(json.dumps(self.rows))
            self.rows[1]["feet"][0]["seat"][0] = .010001
            files[2].write_text(json.dumps(self.rows))
            args = ["check", str(files[0]), str(files[1]), "--compare", str(files[2])]
            with patch.object(sys, "argv", args), patch("builtins.print") as output:
                self.assertEqual(main(), 1)
                self.assertIn("boot", output.call_args.args[0])

    def test_cadence(self):
        self.assertFalse(compare_rates(self.rows,self.rows,.001))
        altered = [dict(r) for r in self.rows]
        altered[1]["speed"] = .7
        self.assertTrue(compare_rates(self.rows,altered,.001))
