import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))


class FigureCheck(unittest.TestCase):
    def setUp(self):
        import figure_2d
        self.compare = figure_2d.compare
        self.ref = dict(pose="standing", top=14, chin=141, sole=867, belt=303, cuff=706)
        self.limits = dict(ratio_tolerance=.1, level_tolerance=.05)

    def check(self, row):
        return self.compare(self.ref, row, **self.limits)

    def test_unchanged_across_offset_and_scale(self):
        sample = {k: v if k == "pose" else 2 * v + 17 for k, v in self.ref.items()}
        self.assertEqual([], self.check(sample)["outside"])

    def test_bad_stance_and_independent_failures(self):
        old = dict(pose="standing", top=75, chin=291, sole=713, belt=429, cuff=619)
        self.assertEqual(["head_count", "belt"], self.check(old)["outside"])
        self.assertEqual(["belt"], self.check(dict(self.ref, belt=380))["outside"])
        self.assertEqual(["head_count"], self.check(dict(self.ref, chin=221))["outside"])

    def test_incomplete_or_incomparable_never_pass(self):
        missing = copy.copy(self.ref)
        del missing["belt"]
        for row in [missing, dict(self.ref, pose="reach"), dict(self.ref, chin=None),
                    dict(self.ref, top=False), dict(self.ref, chin=14), dict(self.ref, cuff=875),
                    dict(self.ref, sole=float("inf")), dict(self.ref, belt=float("nan"))]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.check(row)

    def test_limits_include_exact_boundary(self):
        ref = dict(pose="standing", top=0, chin=18, sole=100, belt=60)
        sample = dict(ref, chin=20, belt=65)
        self.assertEqual([], self.compare(ref, sample, **self.limits)["outside"])
        self.assertEqual(["belt"], self.compare(
            ref, dict(sample, belt=65.0001), **self.limits)["outside"])

    def test_empty_contract_and_invalid_limits(self):
        for field in ("level_tolerance", "ratio_tolerance"):
            for bad in [True, -.1, float("nan"), float("inf")]:
                with self.assertRaises(ValueError):
                    self.compare(self.ref, self.ref, **dict(self.limits, **{field: bad}))
        for row in [dict(pose="standing", top=1, sole=50, chin=8),
                    dict(self.ref, pose="  "), dict(self.ref, head_count=16)]:
            with self.assertRaises(ValueError):
                self.compare(row, row, **self.limits)
