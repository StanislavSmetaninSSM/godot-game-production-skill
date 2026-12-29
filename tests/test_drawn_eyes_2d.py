import copy
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'godot-game-production/scripts'))

from drawn_eyes_2d import assess


class DrawnEyeTests(unittest.TestCase):
    def setUp(self):
        self.plan = dict(ticks=5, visible={'near': [[0,4]], 'far': [[1,4]]}, cels={"open": 1, "slit": .35, "rest": 0, "happy": 0},
                         max_step=.7, min_core=2, check_open=.9,
                         keys={"0": ["open", None], "2": ["rest", "rest"], "4": ["open", "open"]})
        self.frames = []
        for i, cel in enumerate(["open", "slit", "rest", "slit", "open"]):
            eye = dict(cel=cel, game=2 if cel=="open" else 0, close=8 if cel=="open" else 0)
            self.frames.append(dict(tick=i, near=eye, far=copy.copy(eye) if i else None))

    def test_exposures(self):
        self.assertEqual(assess(self.plan, self.frames)["issues"], [])

    def test_missing_inbetween(self):
        self.frames[1]["near"].update(cel="open", game=2, close=3)
        self.assertIn("step", [x["rule"] for x in assess(self.plan,self.frames)["issues"]])

    def test_wrong_closed_expression(self):
        self.frames[2]["far"]["cel"]="happy"
        self.assertEqual(assess(self.plan,self.frames)["issues"][0]["rule"],"key")

    def test_ink_left_behind(self):
        self.frames[2]["near"]["close"]=1
        self.assertEqual(assess(self.plan,self.frames)["issues"][0]["rule"],"closed")

    def test_lost_native(self):
        self.frames[4]["far"]["game"]=1
        self.assertEqual(assess(self.plan,self.frames)["issues"][0]["rule"],"core")

    def test_missing_eye_within_exposures(self):
        self.frames[2]["near"]=None
        self.assertTrue(assess(self.plan,self.frames)["issues"])

    def test_bad_input(self):
        for bad in [self.frames[1:], list(reversed(self.frames)), []]:
            with self.assertRaises(ValueError):
                assess(self.plan,bad)