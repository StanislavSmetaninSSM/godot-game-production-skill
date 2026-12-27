"""Regression cases for moving fur and animated eyelid evidence."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'godot-game-production'/'scripts'))


class SurfaceMotion(unittest.TestCase):
    def test_crossing_between_root_and_tip(self):
        from surface_motion import inspect_tufts
        frames = [[[-.01, .003, .008]], [[-.012, .005, .011]]]
        self.assertTrue(inspect_tufts(frames, count=2)['clear'])
        frames[0][0][1] = -.0005
        self.assertFalse(inspect_tufts(frames, count=2)['clear'])
        frames[0][0][1] = .005
        frames[1][0][0] = .002
        self.assertFalse(inspect_tufts(frames, count=2)['clear'])

    def test_missing_part_or_invalid_measurement(self):
        from surface_motion import inspect_tufts
        for bad in [[], [[[-1, 2]], [[-1, 3]]], [[[-1, 2, 3]], []],
                    [[[-1, 2, 3]], [[-1, 2, float('nan')]]]]:
            with self.assertRaises(ValueError):
                inspect_tufts(bad, count=2)

    def test_two_eyes_open_close_reopen(self):
        from surface_motion import inspect_blink
        rows = [[1,1],[.6,.4],[0,0],[.3,.2],[1,1]]
        self.assertTrue(inspect_blink(rows, closed=2)['closed'])
        rows[2][0] = .05
        self.assertFalse(inspect_blink(rows, closed=2)['closed'])
        rows[2][0] = 0
        rows[0][1] = 0
        self.assertFalse(inspect_blink(rows, closed=2)['closed'])
        with self.assertRaises(ValueError):
            inspect_blink([[1],[0],[1]], closed=1)

    def test_snap_or_reverse(self):
        from surface_motion import inspect_blink
        for v in [[1,1,0,1,1],[1,.2,.6,0,.5,1]]:
            self.assertFalse(inspect_blink([[x,x] for x in v], closed=v.index(0))['closed'])
