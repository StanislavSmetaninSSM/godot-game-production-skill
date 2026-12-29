"""Rendered eye detail must survive the entire held exposure."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))
from eye_finish_2d import compare, assess


class Finish(unittest.TestCase):
    def setUp(self):
        self.a = [[.2, .8, .2], [.4, .6, .4]]
        self.limits = {"lash": {"loss": .15}, "paper": {"contrast": [.7, 1.3], "tone": .08}}
        self.stats = compare(self.a, self.a)
        self.rows = [{"tick": i, "lash": self.stats, "paper": self.stats} for i in range(3, 7)]

    def issues(self):
        return assess([3, 6], self.limits, self.rows)["issues"]

    def test_matched(self):
        self.assertEqual(self.stats["contrast"], 1)
        self.assertEqual(self.stats["loss"], 0)
        self.assertFalse(self.issues())

    def test_flat_paper_same_tone(self):
        self.rows[1]["paper"] = compare(self.a, [[.43] * 3] * 2)
        self.assertEqual(self.issues(), [{"tick": 4, "zone": "paper", "rule": "contrast"}])

    def test_noisy_paper(self):
        self.rows[2]["paper"] = compare(self.a, [[0, 1, 0]] * 2)
        self.assertIn("contrast", [x["rule"] for x in self.issues()])

    def test_wrong_tone(self):
        self.rows[2]["paper"] = compare(self.a, [[v+.15 for v in row] for row in self.a])
        self.assertEqual(self.issues()[0]["rule"], "tone")

    def test_same_area_shifted(self):
        self.rows[3]["lash"] = compare(self.a, [[.8, .2, .2], [.6, .4, .4]])
        self.assertEqual(self.issues(), [{"tick": 6, "zone": "lash", "rule": "loss"}])

    def test_reject_bad_samples(self):
        for b in [[], [[.2]], [[.2, .8], [.4]], [[.1, True, .2]]*2,
                  [[.1, float("nan"), .1]]*2, [[0, 2, 1]]*2, [[0, 0, 0]]*2]:
            with self.assertRaises(ValueError):
                compare(b, self.a)

    def test_missing_tick_or_zone(self):
        for rows in [self.rows[:-1], self.rows[::-1], [dict(self.rows[0], tick=3.)]+self.rows[1:],
                     [{"tick": 3, "lash": self.stats}]+self.rows[1:]]:
            with self.assertRaises(ValueError):
                assess([3, 6], self.limits, rows)

    def test_invalid_limits_or_trace(self):
        for bad in [{}, {"wrong": 2}, {"contrast": [1.5, .7]}, {"loss": False}]:
            with self.assertRaises(ValueError):
                assess([3, 6], dict(self.limits, lash=bad), self.rows)
        self.rows[1]["lash"] = dict(self.stats, loss=-1)
        with self.assertRaises(ValueError):
            self.issues()
