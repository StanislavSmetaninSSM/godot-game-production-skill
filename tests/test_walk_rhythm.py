"""A matched, measured straight. Time and shape must each carry information."""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'godot-game-production'/'scripts'))
from walk_rhythm import inspect_biped


def arc(start, length, side, height, distance, early):
    points = []
    for tick in range(length+1):
        u = tick/length
        f = u + early*u*(1-u)
        points.append([330+distance*f, 4*height*u*(1-u)])
    return (start, side, points)


def check(data):
    return inspect_biped(data, min_interval_span=3, min_air_span=2,
                         min_height_span=3., min_travel_span=7., min_path_delta=.04)


class Walking(unittest.TestCase):
    def good(self):
        return [arc(0, 26, 0, 40, 240, .24), arc(30, 25, 1, 39, 220, .24),
                arc(60, 22, 0, 33, 211, -.18), arc(86, 31, 1, 46, 265, -.16)]

    def test_measured(self):
        info = check(self.good())
        self.assertEqual(info['intervals'], [29, 27, 35])
        self.assertEqual(info['sides'][0]['air_span'], 4)
        self.assertGreater(info['sides'][1]['path_delta'], .06)

    def test_repeat_side_asymmetry_jitter_and_same_pose(self):
        for change in [0, .001]:
            repeated = [arc(30*i, 24+i%2, i%2, 39+9*(i%2)+change*i,
                            222+22*(i%2), .29*(-1)**i) for i in range(4)]
            with self.assertRaises(ValueError):
                check(repeated)
        same = self.good()
        same[2] = arc(60, 22, 0, 33, 211, .24)
        with self.assertRaisesRegex(ValueError, 'path'):
            check(same)

    def test_unvaried_component_fails(self):
        # Change one feature at a time in the second swing on side 0.
        for args in [(60,26,0,33,211,-.18),(60,22,0,40,211,-.18),(60,22,0,33,240,-.18)]:
            rows = self.good()
            rows[2] = arc(*args)
            with self.assertRaises(ValueError):
                check(rows)
        equal = [(34*(i+1)-len(path)+1, side, path)
                 for i, (_, side, path) in enumerate(self.good())]
        with self.assertRaisesRegex(ValueError, 'interval'):
            check(equal)

    def test_invalid(self):
        good = self.good()
        for x in [good[:3], good[::-1], [good[0], good[0]]+good[2:],
                  [(0, True, good[0][2])]+good[1:], [(0,0,[[1,1]])]+good[1:],
                  [(0,0,[[0,0],[1,float('nan')],[3,0]])]+good[1:]]:
            with self.assertRaises(ValueError):
                check(x)
        with self.assertRaises(ValueError):
            inspect_biped(good, min_interval_span=0, min_air_span=2,
                          min_height_span=2, min_travel_span=3, min_path_delta=.05)
