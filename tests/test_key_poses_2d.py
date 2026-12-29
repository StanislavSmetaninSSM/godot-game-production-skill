"""The exposure list is a prediction. Observations come from each draw."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))


class KeyPoses(unittest.TestCase):
    def setUp(self):
        from key_poses_2d import assess
        self.check = assess
        self.plan = dict(
            fps=60, tolerance_px=2, marks={"plant": [11, 40], "next": [20, 40]},
            poses=[dict(drawing=d, ticks=t, support=s) for d, t, s in
                   [("A", 2, "plant"), ("B", 3, "plant"), ("A", 1, "next")]],
            contact=[0, 1, 3, 4])
        self.rows = [dict(tick=i, drawing=d, support="plant" if i < 5 else "next",
                          point=[11 if i < 5 else 20, 40],
                          palm=[i, 10], object=[i, 10 if 1 <= i <= 3 else 2])
                     for i, d in enumerate("AABBBA")]

    def test_reuse_and_moving_palm(self):
        result = self.check(self.plan, self.rows)
        self.assertEqual(result["issues"], [])
        self.assertEqual((result["exposures"], result["drawing_ids"], result["ticks"]), (3, 2, 6))
        self.assertEqual(result["held_ticks"], 3)

    def test_timing_and_cross_key_drift(self):
        for key, value in [("drawing", "A"), ("support", "next"), ("point", [13, 41]),
                           ("object", [2, 1]), ("tick", 1)]:
            with self.subTest(key=key):
                rows = deepcopy(self.rows)
                rows[2][key] = value
                self.assertTrue(self.check(self.plan, rows)["issues"])
        for rows in (self.rows[:-1], self.rows + self.rows[-1:],
                     self.rows[:1] + self.rows[2:] + self.rows[1:2]):
            self.assertTrue(self.check(self.plan, rows)["issues"])

    def test_approach_and_release_must_be_free(self):
        for i in (0, 4):
            rows = deepcopy(self.rows)
            rows[i]["object"] = rows[i]["palm"]
            self.assertTrue(self.check(self.plan, rows)["issues"])

    def test_sides_of_same_mark_can_hide_a_jump(self):
        self.rows[1]["point"] = [9, 40]
        self.rows[2]["point"] = [13, 40]
        self.assertIn("2 support jump", self.check(self.plan, self.rows)["issues"])

    def test_grip_at_clip_boundaries(self):
        self.plan["contact"] = [0, 1, 5, None]
        for row in self.rows[4:]:
            row["object"] = row["palm"]
        self.assertFalse(self.check(self.plan, self.rows)["issues"])
        self.plan["contact"] = [None, 0, 5, None]
        self.assertIn("0 lost contact", self.check(self.plan, self.rows)["issues"])
        for bad in ([None, 1, 5, None], [0, 1, 4, None]):
            self.plan["contact"] = bad
            with self.assertRaises(ValueError):
                self.check(self.plan, self.rows)

    def test_bad_evidence(self):
        for key, value in [("tick", False), ("point", [1, float("nan")]),
                           ("palm", [1]), ("drawing", " "), ("object", [False, 3])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(self.plan, [dict(self.rows[0], **{key: value})] + self.rows[1:])
        del self.rows[2]["palm"]
        with self.assertRaises(ValueError):
            self.check(self.plan, self.rows)

    def test_reject_vacuous_plans(self):
        for changes in [dict(poses=[]), dict(marks={}), dict(fps=True), dict(tolerance_px=-1),
                        dict(contact=[0, 1, 4, 4]), dict(contact=[0, 1, 3, 6]),
                        dict(poses=[dict(drawing="A", ticks=1, support="plant")]*6)]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.check(dict(self.plan, **changes), self.rows)
        self.plan["poses"][0]["ticks"] = 1.5
        with self.assertRaises(ValueError):
            self.check(self.plan, self.rows)

    def test_optional_contact_and_flight(self):
        del self.plan["contact"]
        self.plan["poses"][-1]["support"] = None
        self.rows[-1].update(support=None, point=None)
        self.rows[1]["point"] = [13, 40]
        self.assertFalse(self.check(self.plan, self.rows)["issues"])
