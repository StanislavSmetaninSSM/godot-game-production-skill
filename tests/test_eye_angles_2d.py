from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))
from eye_angles_2d import assess


class EyeAngleTests(unittest.TestCase):
    def setUp(self):
        self.plan = dict(ticks=3, profile=[[0, 0], [2, 2]], tolerance=.05,
                         marks={"0": {"near": [4, 10]},
                                "1": {"near": [8, 10], "far": [6, 10]}})
        self.rows = [
            dict(tick=0, sheet="profile", near=[8, 20], far=None),
            dict(tick=1, sheet="pair", near=[16, 20], far=[12, 20]),
            dict(tick=2, sheet="profile", near=None, far=None),
        ]

    def rules(self):
        return [i["rule"] for i in assess(self.plan, self.rows)["issues"]]

    def test_valid_and_closed_exit(self):
        self.assertEqual(self.rules(), [])

    def test_wrong_sheet_on_return(self):
        self.rows[2]["sheet"] = "pair"
        self.assertIn("sheet", self.rules())

    def test_profile_leak(self):
        self.rows[0]["far"] = [2, 3]
        self.assertIn("far_visible", self.rules())

    def test_bad_shape_not_averaged_away(self):
        self.rows[1]["near"] = [14, 20]
        self.assertEqual(self.rules(), ["aspect"])

    def test_missing_far_measurement(self):
        self.rows[1]["far"] = None
        self.assertIn("missing", self.rules())

    def test_malformed(self):
        for dims in ([0, 1], [1, -1], [float("nan"), 1], [None], [1, True]):
            self.rows[0]["near"] = dims
            with self.assertRaises(ValueError):
                self.rules()

    def test_profile_and_pair_required(self):
        del self.plan["marks"]["0"]
        with self.assertRaises(ValueError):
            self.rules()

    def test_missing_frame(self):
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.rules()