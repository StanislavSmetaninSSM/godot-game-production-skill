import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production/scripts"))
from face_silhouette_2d import assess


class SilhouetteTest(unittest.TestCase):
    def setUp(self):
        self.plan = dict(ticks=8, passes=[[0,3,"out"],[4,7,"back"]], ratio=.65,
                         zones={k:dict(rays=2, step=1.2, min_travel=2) for k in ("nose","jaw")})
        self.old = [dict(tick=i, nose=[a,3], jaw=[5,a]) for i,a in enumerate([1,1,4,4,4,4,1,1])]
        self.new = [dict(tick=i, nose=[a,3], jaw=[5,a]) for i,a in enumerate([1,2,3,4,4,3,2,1])]

    def test_smooth(self):
        result = assess(self.plan,self.old,self.new)
        self.assertEqual(result["issues"],[])
        self.assertEqual([(r["before"],r["after"]) for r in result["results"]], [(3,1)]*4)

    def test_original_defect_is_detected_in_each_direction(self):
        bad = assess(self.plan,self.old,self.old)["issues"]
        self.assertEqual(len([r for r in bad if r["rule"]=="step"]),4)

    def test_one_ray_on_return(self):
        self.new[6]["jaw"][0] += 4
        fail = assess(self.plan,self.old,self.new)["issues"]
        self.assertIn(dict(direction="back",zone="jaw",rule="step"),fail)

    def test_static(self):
        for row in self.new:
            row["nose"] = [1,1]
        self.assertEqual([i["rule"] for i in assess(self.plan,self.old,self.new)["issues"]],["travel"]*2)

    def test_missing_ticks_or_rays(self):
        for change in (lambda t:t.pop(),lambda t:t[2].update(tick=1),lambda t:t[1]["jaw"].pop()):
            frames = copy.deepcopy(self.new)
            change(frames)
            with self.assertRaises(ValueError):
                assess(self.plan,self.old,frames)

    def test_invalid_radius(self):
        for bad in (float("inf"),float("nan"),-1,True,None):
            self.old[2]["jaw"][0] = bad
            with self.assertRaises(ValueError):
                assess(self.plan,self.old,self.new)

    def test_bad_config(self):
        for bad in (dict(zones={}),dict(passes=[[0,3,"out"],[3,6,"back"]]),
                    dict(ratio=1),dict(passes=[[0,3,"out"],[4,7,"out"]])):
            with self.assertRaises(ValueError):
                assess(dict(self.plan,**bad),self.old,self.new)

    def test_relative_limit(self):
        self.plan["ratio"] = .25
        self.assertEqual([i["rule"] for i in assess(self.plan,self.old,self.new)["issues"]],["ratio"]*4)
