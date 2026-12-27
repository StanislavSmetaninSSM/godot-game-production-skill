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


class Repetition(unittest.TestCase):
    def passage(self):
        block = [(32,30,.25),(29,25,-.06),(26,21,-.21),(33,37,.31)]
        result = []
        t = 0
        for i, (n,h,a) in enumerate(block*9):
            result.append(arc(t,n-3,i%2,h,8*n,a))
            t += n
        return result

    def report(self, rows):
        from walk_rhythm import recurrence
        return recurrence(rows, max_tick_difference=1, height_error=2.,
                          distance_error=5., path_error=.03)

    def test_recurring_phrase_despite_asymmetry(self):
        rows = self.passage()
        for i, (_, _, p) in enumerate(rows):
            for pt in p:
                pt[0]+=i*30
                pt[1]*=1.001**(i%3)
        r=self.report(rows)
        self.assertEqual(r['period'],4)
        self.assertEqual(r['consecutive_matches'],32)
        self.assertEqual(r['fraction'],1.)

    def test_small_sample_different_gaits_invalid_time(self):
        rows = self.passage()
        with self.assertRaises(ValueError):
            self.report(rows[:8])
        with self.assertRaises(ValueError):
            self.report(rows+rows)
        altered=[arc(t,n%2+18,n%2,20+n*3,188,.24) for n,(t,_,_) in enumerate(rows)]
        self.assertEqual(self.report(altered)['fraction'],0.)
        altered=self.passage()
        altered[22]=(altered[22][0],0,arc(0,20,0,18,140,.1)[2])
        self.assertLess(self.report(altered)['fraction'],1.)



class LandingIntervals(unittest.TestCase):
    def match(self, ticks, separation=1, error=1):
        from walk_rhythm import matching_intervals
        return matching_intervals(ticks, max_tick_difference=error,
                                  min_separation_ticks=separation)

    def test_pair_farther_than_a_third_of_the_walk(self):
        ticks = [3, 36, 66, 94, 132, 168, 202, 234, 263, 291]
        self.assertEqual(self.match(ticks, 199), dict(intervals=3,
                         ticks=[3, 202], end_ticks=[94, 291]))
        self.assertIsNone(self.match(ticks, 200))
        self.assertEqual(self.match(ticks, 190, 0)['intervals'], 1)

    def test_windows_must_be_disjoint_and_on_the_same_foot(self):
        self.assertEqual(self.match(list(range(0, 241, 30)))['intervals'], 4)
        self.assertIsNone(self.match([0, 11, 26, 45, 56, 71, 90]))
        for invalid in ([0, 0, 4], [0, 2.5, 5], [-1, 1, 2], [True, 3], [], [3]):
            with self.assertRaises(ValueError):
                self.match(invalid)
        for shift, error in ((0, 0), (False, 2), (1, -1), (1, .3)):
            with self.assertRaises(ValueError):
                self.match([0, 6, 10], shift, error)



class LongPace(unittest.TestCase):
    def test_rhythm_can_start_on_the_other_foot(self):
        from walk_rhythm import matching_intervals
        ticks = [0, 11, 26, 45, 56, 71, 90]
        self.assertEqual(matching_intervals(ticks, max_tick_difference=0,
                         min_separation_ticks=1, same_foot=False),
                         dict(intervals=3, ticks=[0, 45], end_ticks=[45, 90]))
        with self.assertRaises(ValueError):
            matching_intervals(ticks, max_tick_difference=0, min_separation_ticks=1,
                               same_foot=None)

    def test_constraints_apply_to_contacts_not_clip_lengths(self):
        from walk_rhythm import plan_steps, matching_intervals
        offsets = {n:n-(1 if n < 30 else 2) for n in range(25, 36)}
        targets = [30, 32, 33, 32, 30, 28, 27, 28]*10
        options = dict(max_change=4, max_interval_change=4, limits={0:3, 1:5, 2:9})
        steps = plan_steps(targets, offsets, **options)
        self.assertEqual(steps, plan_steps(targets, offsets, **options))
        self.assertEqual(len(steps), len(targets))
        heels = []
        t = 0
        for n in steps:
            heels.append(t+offsets[n])
            t += n
        gaps = [b-a for a,b in zip(heels, heels[1:])]
        for seq in (steps, gaps):
            self.assertLessEqual(max(abs(a-b) for a,b in zip(seq,seq[1:])), 4)
        for tol, limit in options['limits'].items():
            pair = matching_intervals(heels, max_tick_difference=tol,
                                      min_separation_ticks=1, same_foot=False)
            if pair:
                self.assertLessEqual(pair['intervals'], limit)

    def test_planner_rejects_overlapping_motifs_even_in_a_short_passage(self):
        from walk_rhythm import plan_steps, matching_intervals
        # Six identical gaps fit two disjoint triples, or two overlapping runs of five.
        pair = matching_intervals([28 + i*30 for i in range(7)], max_tick_difference=0,
                                  min_separation_ticks=1, same_foot=False)
        self.assertEqual(pair['intervals'], 3)
        with self.assertRaisesRegex(ValueError, 'no feasible sequence'):
            plan_steps([30]*7, {30:28}, max_change=3, max_interval_change=4, limits={0:4})

    def test_infeasible_or_invalid_input_is_not_silently_relaxed(self):
        from walk_rhythm import plan_steps
        for targets, offsets, limits in (([30]*20, {30:28}, {1:4}),
                ([30], {30:31}, {0:2}), ([float('nan')], {30:28}, {0:2}),
                ([30], {30:28}, {True:2}), ([], {30:28}, {0:2})):
            with self.assertRaises(ValueError):
                plan_steps(targets, offsets, max_change=3, max_interval_change=4, limits=limits)
