import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "godot-game-production"
sys.path.insert(0, str(ROOT / "scripts"))
from body_2d import inspect_window


def sample(rate=1):
    frames = []
    for t in range(60):
        def point(x, y):
            z = complex(x, y) * complex(math.cos(t / 8), math.sin(t / 8)) * (1 + .01*t)
            return [z.real + t * 4, z.imag + 80]

        k = t // rate
        frames.append(dict(tick=t, hip=point(0, 0), neck=point(0, -100),
                           knee=point(k, 65), hand=point(k*2, -34), cape=point(t, 30)))
    return frames


class BodyMotion(unittest.TestCase):
    def check_clip(self, rows, **kw):
        return inspect_window(rows, ('hip', 'neck'), {'legs': ['knee'], 'arms': ['hand']},
                              0, 59, epsilon=.25, **kw)

    def test_motion(self):
        result = self.check_clip(sample())
        self.assertEqual(result['arms']['changes'], 59)
        self.assertEqual(result['legs']['longest_hold'], 0)

    def test_static_translation_rotation_scale_and_accessory(self):
        for rate in [60, 5]:
            with self.assertRaisesRegex(ValueError, 'legs'):
                self.check_clip(sample(rate))

    def test_frozen_arm_cannot_hide_behind_walk(self):
        rows = sample()
        for row, rigid in zip(rows, sample(60)):
            row['hand'] = rigid['hand']
        with self.assertRaisesRegex(ValueError, 'arms'):
            self.check_clip(rows)

    def test_approved_hold(self):
        report = self.check_clip(sample(3), max_hold=2)
        self.assertEqual(report['legs']['longest_hold'], 2)
        with self.assertRaises(ValueError):
            self.check_clip(sample(3), max_hold=1)

    def test_unusable_samples(self):
        for key, bad in [('tick', 3), ('hand', None), ('knee', [math.inf, 0]),
                         ('knee', [True, 0]), ('neck', sample()[6]['hip'])]:
            rows = sample()
            rows[6][key] = bad
            with self.assertRaises(ValueError):
                self.check_clip(rows)
        with self.assertRaises(ValueError):
            self.check_clip(sample()[:-1])
        with self.assertRaises(ValueError):
            self.check_clip(sample(), max_hold=59)
        with self.assertRaises(ValueError):
            inspect_window(sample(), ('hip', 'neck'), {}, 0, 59, epsilon=.25)

    def test_routes(self):
        for path in ['SKILL.md', 'references/2d-smooth-motion.md', 'references/2d-rigging.md']:
            self.assertIn('2d-body-motion.md', (ROOT / path).read_text(encoding='utf8'))
        guide = (ROOT / 'references/2d-body-motion.md').read_text(encoding='utf8')
        self.assertIn('inspect_window', guide)
