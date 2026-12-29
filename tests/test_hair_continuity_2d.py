import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"godot-game-production/scripts"))
from hair_continuity_2d import assess


class HairTests(unittest.TestCase):
    def setUp(self):
        self.plan = dict(ticks=8, passes=[[0,3,"out"],[4,7,"back"]],
                         zones=["bang","ear"], min_motion=.002, max_change=.18,
                         max_mean=12., max_peak_ratio=.6)
        self.rows = [dict(tick=i, bang=[.04,3.], ear=[.08,4.])
                     for i in (1,2,3,5,6,7)]
        self.old = copy.deepcopy(self.rows)
        for i in (1,4):
            self.old[i].update(bang=[.26,24],ear=[.32,23])

    def score(self):
        return assess(self.plan,self.old,self.rows)

    def test_new_and_previous(self):
        self.assertFalse(self.score()["issues"])
        self.assertTrue(assess(self.plan,self.old,self.old)["issues"])

    def test_separate_directions(self):
        self.rows[4]["ear"]=[.31,25]
        self.assertEqual({(x["zone"],x["direction"]) for x in self.score()["issues"]},
                         {("ear","back")})

    def test_missing_or_repeated(self):
        self.rows[-1]["tick"]=6
        with self.assertRaises(ValueError):
            self.score()
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.score()

    def test_bad_observations(self):
        for value in [[-1,3],[.2,float("nan")],[.1,256],[True,0],[.4],None]:
            self.rows[0]["ear"]=value
            with self.assertRaises(ValueError):
                self.score()

    def test_not_enough_progress(self):
        self.rows[1]["bang"]=[.17,10]
        self.assertIn("ratio",{x["rule"] for x in self.score()["issues"]})

    def test_no_motion(self):
        for row in self.rows: row["ear"]=[0.,0.]
        self.assertIn("static",{x["rule"] for x in self.score()["issues"]})

    def test_absolute_mean(self):
        self.rows[1]["bang"]=[.04,13]
        self.assertIn("mean",{x["rule"] for x in self.score()["issues"]})

    def test_bad_plan(self):
        for k,v in [("passes",[[0,3,"out"]]),("zones",["ear","ear"]),("max_peak_ratio",1)]:
            with self.assertRaises(ValueError):
                assess(dict(self.plan,**{k:v}),self.old,self.rows)