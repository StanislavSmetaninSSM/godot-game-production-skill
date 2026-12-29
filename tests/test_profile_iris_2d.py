"""Regression cases for a visible iris at the nose-side edge of an open eye."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production/scripts"))
from profile_iris_2d import assess


class ProfileIris(unittest.TestCase):
    def setUp(self):
        self.pose = dict(left=10, right=24, height=46, pupil=14, gap=0)
        self.plan = dict(ticks=7, hold=[2, 4], reference=self.pose,
                         limits=dict(left=2, right=2, height=3, pupil=2, gap=1, width=2),
                         max_step=5, min_native=3)
        self.rows = [dict(tick=t, native=6, **self.pose) for t in range(7)]

    def rules(self):
        return {e['rule'] for e in assess(self.plan, self.rows)['issues']}

    def test_both_orientations(self):
        self.assertFalse(self.rules())
        self.pose["pupil"] = 21
        for row in self.rows:
            row["pupil"] = 21
        self.assertFalse(self.rules())

    def test_full_disk_even_when_center_is_good(self):
        self.rows[3].update(left=8,right=26)
        self.assertEqual(self.rules(), {"width"})

    def test_green_edge_on_wrong_side(self):
        self.rows[4]["pupil"] = 20
        self.assertIn("pupil",self.rules())

    def test_stray_white(self):
        self.rows[2]["gap"] = 2
        self.assertEqual(self.rules(), {"gap"})

    def test_missing_at_game_scale_outside_hold(self):
        self.rows[5]["native"] = 0
        self.assertEqual(self.rules(), {"native"})

    def test_return_pop(self):
        self.rows[6].update(left=19,right=33,pupil=23)
        self.assertEqual(self.rules(), {"step"})

    def test_full_coverage_and_limits(self):
        for value in [None, True, -2, float("nan")]:
            data=deepcopy(self.rows)
            data[2]["height"]=value
            with self.assertRaises(ValueError):
                assess(self.plan, data)
        for data in (self.rows[:-1],self.rows[::-1]):
            with self.assertRaises(ValueError):
                assess(self.plan, data)

    def test_bad_hold(self):
        for pair in [[2,2],[0,4],[3,7],[True,4]]:
            with self.assertRaises(ValueError):
                assess(dict(self.plan,hold=pair),self.rows)

    def test_pupil_outside_pigment(self):
        self.rows[2]['pupil']=25
        with self.assertRaises(ValueError):
            self.rules()
