"""Frame presentation checks must catch problems hidden by average fps."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

scripts = Path(__file__).resolve().parents[1] / 'godot-game-production' / 'scripts'
sys.path.insert(0, str(scripts))


class Presentation(unittest.TestCase):
    def setUp(self):
        self.frames = [[round(k * 1e6 / 60), k] for k in range(5400)]

    def measure(self, rows):
        from frame_pacing import measure
        return measure(rows, count=5400, fps=60)

    def test_clean_includes_first_interval(self):
        result = self.measure(self.frames)
        self.assertTrue(result['stable'])
        self.assertEqual(result['intervals'], 5399)
        self.assertAlmostEqual(result['max_ms'], 16.667)

    def test_inclusive_quarter_interval_and_phase_boundary(self):
        self.frames[1][0] = 12500
        accepted = self.measure(self.frames)
        self.assertTrue(accepted["stable"])
        self.assertEqual(accepted["outside_quarter_frame"], 0)
        self.frames[1][0] -= 1
        rejected = self.measure(self.frames)
        self.assertFalse(rejected["stable"])
        # Both 12,499 us and its 20,834 us catch-up interval miss the bound.
        self.assertEqual(rejected["outside_quarter_frame"], 2)

    def test_phase_boundary_without_long_intervals(self):
        self.frames[1][0] = 14583
        self.frames[2][0] = 29167
        self.frames[3][0] = 45834
        self.frames[4][0] = 62500
        self.frames[5][0] = 81250
        self.assertTrue(self.measure(self.frames)["stable"])
        self.frames[4][0] -= 1
        result = self.measure(self.frames)
        self.assertFalse(result["stable"])
        self.assertEqual(result["outside_quarter_frame"], 0)

    def test_one_hitch_hidden_by_average(self):
        self.frames[1][0] += 12000
        result = self.measure(self.frames)
        self.assertAlmostEqual(result['mean_fps'], 60, places=4)
        self.assertFalse(result['stable'])
        self.assertEqual(result['worst_interval_end_tick'], 1)
        self.assertEqual(result['outside_quarter_frame'], 2)

    def test_drift_without_bad_intervals(self):
        for k in range(31):
            self.frames[100+k][0] += min(k, 30-k) * 380
        result = self.measure(self.frames)
        self.assertFalse(result['stable'])
        self.assertGreater(result['max_abs_phase_ms'], 5.)
        self.assertLess(result['max_abs_interval_error_ms'], 1.)

    def test_chronic_jitter_and_wrong_speed(self):
        for k in range(80):
            self.frames[k*2+1][0] += 1800
        result = self.measure(self.frames)
        self.assertFalse(result['stable'])
        self.assertGreater(result['p99_abs_interval_error_ms'], 1.)
        for k, row in enumerate(self.frames):
            row[0] = round(k * 1e6 / 50)
        self.assertFalse(self.measure(self.frames)['stable'])

    def test_missing_tick_duplicate_time_and_short_run(self):
        for row in ([16667, 0], [16667, 2], [0, 1], [16667, True], [float('nan'), 1]):
            with self.assertRaises(ValueError):
                self.measure([self.frames[0], row, *self.frames[2:]])
        with self.assertRaises(ValueError):
            self.measure(self.frames[:-1])

    def test_cli_rejects_fixed_step_capture_and_reports_hitch(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'log.json'
            self.frames[3][0] += 11000
            for mode in ('film', 'live'):
                path.write_text(json.dumps(dict(draws=self.frames, mode=mode)), encoding='utf8')
                run = subprocess.run([sys.executable, str(scripts / 'frame_pacing.py'),
                                      str(path), '--count', '5400'], capture_output=True, text=True)
                self.assertEqual(run.returncode, 2 if mode == 'film' else 1)
                if mode == 'live':
                    self.assertFalse(json.loads(run.stdout)['stable'])
