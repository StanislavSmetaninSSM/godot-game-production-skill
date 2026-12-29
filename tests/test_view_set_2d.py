"""A complete multi-view record must distinguish hidden parts from missing evidence."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))


class Turnaround(unittest.TestCase):
    def setUp(self):
        import view_set_2d
        self.check = view_set_2d.assess
        self.brief = {
            "master": dict(top=10, sole=710, chin=110, belt=250, cuff=590, hem=450),
            "tolerance": .05, "head_tolerance": .10,
            "views": {
                "front": dict(hidden=[], cues=dict(eyes="two", scarf="viewer-left")),
                "rear": dict(hidden=["chin", "belt"], cues=dict(eyes="none", scarf="viewer-right")),
            }}
        self.rows = [
            dict(slot="front", observed="front", pixels="a"*64, levels=self.brief["master"].copy(),
                 cues=dict(eyes="two", scarf="viewer-left")),
            dict(slot="rear", observed="rear", pixels="b"*64,
                 levels=dict(top=20, sole=370, chin=None, belt=None, cuff=310, hem=240),
                 cues=dict(eyes="none", scarf="viewer-right")),
        ]

    def test_hidden_and_scaled(self):
        out = self.check(self.brief, self.rows[::-1])
        self.assertEqual([], out["issues"])
        self.assertIsNone(out["views"]["rear"]["head_count"])
        self.assertEqual(7, out["views"]["front"]["head_count"])

    def test_missing_duplicated_or_mislabeled(self):
        for rows in (self.rows[:1], self.rows + self.rows[:1], [self.rows[0]]*2):
            with self.assertRaises(ValueError):
                self.check(self.brief, rows)
        for k, value in [("observed", "front"), ("pixels", "a"*64), ("pixels", "x")]:
            with self.subTest(k=k), self.assertRaises(ValueError):
                self.check(self.brief, [self.rows[0], dict(self.rows[1], **{k: value})])

    def test_missing_anchors_or_invented_hidden_coordinates(self):
        for level, value in [("chin", 60), ("belt", 132), ("hem", None), ("cuff", True),
                             ("hem", 410), ("cuff", float("nan"))]:
            rows = deepcopy(self.rows)
            rows[1]["levels"][level] = value
            with self.subTest(level=level), self.assertRaises(ValueError):
                self.check(self.brief, rows)
        for key in ("cues", "levels"):
            rows = deepcopy(self.rows)
            rows[1][key].popitem()
            with self.assertRaises(ValueError):
                self.check(self.brief, rows)

    def test_swapped_side_wrong_head_and_coat(self):
        self.rows[1]["cues"]["scarf"] = "viewer-left"
        self.rows[0]["levels"]["chin"] = 135
        self.rows[1]["levels"]["hem"] = 200
        self.assertCountEqual(self.check(self.brief, self.rows)["issues"],
                              ["rear.scarf", "front.head_count", "rear.hem"])

    def test_bad_plan_cannot_pass(self):
        for updates in (dict(tolerance=float("nan")), dict(head_tolerance=True),
                        dict(views={}), dict(tolerance=-1)):
            with self.assertRaises(ValueError):
                self.check(dict(self.brief, **updates), self.rows)
        self.brief["views"]["rear"]["hidden"].append("hem")
        self.rows[1]["levels"]["hem"] = None
        with self.assertRaises(ValueError):
            self.check(self.brief, self.rows)
