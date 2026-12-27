"""Regression cases for rendered contours, aperture and head-local acting."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'godot-game-production' / 'scripts'))
import face_quality as fq


class FaceQuality(unittest.TestCase):
    def test_mouth_tracks_one_continuous_run_per_visible_column(self):
        # Ordered vertical strips. The second strip catches the old smile.
        closed = [[0, 1, 0, 0, 0], [0, 0, 1, 0, 0]]
        parted = [[0, 1, 1, 0, 0], [0, 1, 1, 1, 0]]
        bad = [parted[0], [0, 1, 0, 1, 0]]
        for mid, expected in ((parted, True), (bad, False)):
            result = fq.inspect_mouth([closed, mid, closed], count=3, columns=2, height=5)
            self.assertEqual(result['ok'], expected)
            self.assertEqual(result['bad_frames'], [] if expected else [1])
            self.assertEqual(result['first_bad'], None if expected else (1, 1, 'split'))

    def test_mouth_flags_clipped_and_missing_columns_without_averaging(self):
        frames = [[[0, 0, 0], [0, 0, 0]], [[1, 1, 0], [0, 1, 1]], [[0, 1, 0]] * 2]
        result = fq.inspect_mouth(frames, count=3, columns=2, height=3)
        self.assertFalse(result['ok'])
        self.assertEqual(result['bad_frames'], [0, 1])
        self.assertEqual(result['first_bad'], (0, 0, 'missing'))
        self.assertEqual(result['counts'], {'missing': 2, 'clipped': 2, 'split': 0})

    def test_mouth_rejects_partial_and_non_binary_measurements(self):
        for frames in ([], [[]], [[[0, 1]]], [[[0, 1, 0], [0, 1, 0]]],
                       [[[0, 255, 0]]], [[[0, True, 0]]], [[[0, .5, 0]]]):
            with self.subTest(frames=frames), self.assertRaises(ValueError):
                fq.inspect_mouth(frames, count=1, columns=1, height=3)
        with self.assertRaises(ValueError):
            fq.inspect_mouth([[[0, 1, 0]], [[0, 1, 2]]], count=2, columns=1, height=3)
        with self.assertRaises(ValueError):
            fq.inspect_mouth([[[0, 1]]], count=1, columns=1, height=2)

    def test_single_leaked_pixel_fails_even_when_other_views_are_clean(self):
        rows = [(100, 0), (0, 0), (9, 0)]
        self.assertTrue(fq.inspect_contour(rows, count=3)['ok'])
        rows[2] = (9, 1)
        result = fq.inspect_contour(rows, count=3)
        self.assertFalse(result['ok'])
        self.assertEqual(result['first_bad'], 2)
        self.assertEqual(result['max_leak_px'], 1)
        self.assertFalse(fq.inspect_contour([(0, 0)], count=1)['ok'])

    def test_contour_requires_complete_nonnegative_pixel_counts(self):
        for row in ((5,), (2, 3), (-1, 0), (2, -1), (2.5, 0), (2, False), None):
            with self.subTest(row=row), self.assertRaises(ValueError):
                fq.inspect_contour([row], count=1)
        for count in (0, True, 2):
            with self.subTest(count=count), self.assertRaises(ValueError):
                fq.inspect_contour([(2, 0)], count=count)

    def test_large_step_in_one_eye_is_not_averaged_away(self):
        # Left mask counts from EmberXYZ frames 81-93. Give the other eye a smooth blink.
        left = [18783, 18753, 18608, 12755, 3686, 0, 0, 0, 3686, 12740, 18470, 18585, 18586]
        right = [1, .9, .7, .5, .2, 0, 0, 0, .2, .4, .6, .8, 1]
        rows = [(a / 18783, b) for a, b in zip(left, right)]
        result = fq.inspect_blink(rows)
        self.assertFalse(result['ok'])
        self.assertAlmostEqual(result['max_step'], 9069 / 18783)
        a, b = result['per_eye']
        self.assertFalse(a['ok'])
        self.assertTrue(b['ok'])
        self.assertEqual(a['peak_frame'], 4)
        self.assertEqual(a['closed_frames'], 3)
        self.assertTrue(fq.inspect_blink(rows, max_step=.49)['ok'])

    def test_every_phase_including_reopening_has_a_step_limit(self):
        a = [1, .68, .4, .12, 0, .2, .45, .74, .98]
        self.assertTrue(fq.inspect_blink(list(zip(a, a)))['ok'])
        for index, value in ((0, .97), (4, .005), (6, .55), (8, .9)):
            b = a.copy()
            b[index] = value
            with self.subTest(index=index):
                self.assertFalse(fq.inspect_blink(list(zip(a, b)))['ok'])

    def test_measurement_noise_does_not_hide_a_reversal_or_second_blink(self):
        a = [1, .75, .5, .505, .25, 0, .25, .5, .75, 1]
        rows = list(zip(a, a))
        self.assertTrue(fq.inspect_blink(rows)['ok'])
        self.assertFalse(fq.inspect_blink(rows, noise=0)['ok'])
        rows.insert(4, (.513, .513))
        self.assertFalse(fq.inspect_blink(rows)['ok'])
        self.assertFalse(fq.inspect_blink(list(zip(a * 2, a * 2)))['ok'])

    def test_both_eyes_must_close_together_and_pass_through_intermediate_poses(self):
        a = [1, .75, .5, .25, 0, .25, .5, .75, 1]
        rows = list(zip(a + [1], [1] + a))
        self.assertFalse(fq.inspect_blink(rows)['ok'])
        snap = [(1, 1), (0, 0), (1, 1)]
        self.assertFalse(fq.inspect_blink(snap, max_step=1)['ok'])

    def test_calibrated_open_and_closed_thresholds(self):
        a = [.96, .75, .5, .25, .01, .25, .5, .75, .96]
        rows = list(zip(a, a))
        self.assertFalse(fq.inspect_blink(rows)['ok'])
        self.assertTrue(fq.inspect_blink(rows, open_min=.96, closed_max=.01)['ok'])

    def test_invalid_apertures_and_thresholds_are_rejected(self):
        for row in ((1,), (1, 2), (.5, -.1), (True, 0), (0, float('nan')), None):
            with self.subTest(row=row), self.assertRaises(ValueError):
                fq.inspect_blink([(1, 1), row, (1, 1)])
        for kwargs in ({'max_step': True}, {'max_step': 0}, {'noise': -1},
                       {'open_min': .4, 'closed_max': .4}, {'open_min': float('inf')}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                fq.inspect_blink([(1, 1), (0, 0), (1, 1)], **kwargs)
        with self.assertRaises(ValueError):
            fq.inspect_blink([])

    def test_each_required_channel_must_clear_its_own_noise_floor(self):
        rows = [dict(frame=0, gaze=-.1, brow=.5), dict(frame=1, gaze=.1, brow=.501)]
        minimums = dict(gaze=.2, brow=.05)
        result = fq.inspect_expression(rows, count=2, min_ranges=minimums)
        self.assertFalse(result['ok'])
        self.assertEqual(result['flat'], ['brow'])
        self.assertAlmostEqual(result['ranges']['brow'], .001)
        rows[1]['brow'] = .6
        self.assertTrue(fq.inspect_expression(rows, count=2, min_ranges=minimums)['ok'])

    def test_reject_missing_reordered_and_nonnumeric_expression_data(self):
        first = dict(frame=0, mouth=1)
        last = dict(frame=1, mouth=0)
        for row in (first, {'frame': 2}, {'mouth': 1}, {'frame': 1}, None,
                    dict(frame=True, mouth=0), dict(frame=1, mouth=False),
                    dict(frame=1, mouth=float('inf'))):
            with self.subTest(row=row), self.assertRaises(ValueError):
                fq.inspect_expression([first, row], count=2, min_ranges={'mouth': .1})
        for limits in ({}, {'frame': 1}, {'mouth': 0}, {'mouth': float('nan')}):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                fq.inspect_expression([first, last], count=2, min_ranges=limits)
        with self.assertRaises(ValueError):
            fq.inspect_expression([first, last], count=3, min_ranges={'mouth': .1})

    def test_expression_must_have_a_finite_representable_excursion(self):
        for low, high in ((-1e308, 1e308), (0, 10**400)):
            rows = [dict(frame=0, gaze=low), dict(frame=1, gaze=high)]
            with self.subTest(high=high), self.assertRaises(ValueError):
                fq.inspect_expression(rows, count=2, min_ranges={'gaze': .1})


if __name__ == '__main__':
    unittest.main()
