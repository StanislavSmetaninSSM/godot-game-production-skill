import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production/scripts"))
from face_silhouette_2d import assess_first


class FirstTurnTests(unittest.TestCase):
    def setUp(self):
        self.plan = dict(ticks=10, passes=[[0,4,"out"],[5,9,"back"]],
                         zones={k:dict(rays=2,step=1.1,min_travel=3.5,tolerance=.3,
                                       start=[1,2],end=[5,2]) for k in ("nose","jaw")})
        self.frames = [dict(tick=i,nose=[n,2],jaw=[n,2])
                       for i,n in enumerate([1,2,3,4,5,5,4,3,2,1])]

    def score(self):
        return assess_first(self.plan,self.frames)

    def test_no_prior_take(self):
        result=self.score()
        self.assertEqual(result["issues"],[])
        self.assertEqual(len(result["results"]),4)

    def test_smooth_but_different_identity(self):
        for r in self.frames:
            r["nose"][1] += 1
        self.assertEqual([x["rule"] for x in self.score()["issues"]],["endpoints"]*2)

    def test_one_frame_jump_in_one_direction(self):
        self.frames[7]["jaw"][1] += 1.2
        self.assertEqual(self.score()["issues"],[dict(direction="back",zone="jaw",rule="step")])

    def test_stationary_rejected(self):
        for r in self.frames: r["nose"][0]=3
        self.assertEqual(sum(x["rule"]=="travel" for x in self.score()["issues"]),2)

    def test_return_must_reverse(self):
        for i in range(5): self.frames[5+i]["nose"]=self.frames[i]["nose"]
        self.assertIn(dict(direction="back",zone="nose",rule="endpoints"),self.score()["issues"])

    def test_invalid_targets(self):
        for value in (None,[4],[2,-1],[5,float('nan')],[True,2]):
            self.plan["zones"]["jaw"]["end"]=value
            with self.assertRaises(ValueError): self.score()

    def test_missing_frame(self):
        self.frames.pop(4)
        with self.assertRaises(ValueError): self.score()

    def test_no_mixing_modes(self):
        self.plan["ratio"]=.4
        with self.assertRaises(ValueError): self.score()
