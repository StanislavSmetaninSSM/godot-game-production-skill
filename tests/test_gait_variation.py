from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "godot-game-production"
sys.path.insert(0, str(ROOT / 'scripts'))
from gait_variation import assess_steps, lag_ticks


def samples():
    # contact, lifted, held to the next contact
    return [dict(paw=i, tick=t+10*i, point=[x, i * 0.2], lift=h)
            for t, x, h in [(10,0.,.061),(59,.74,.080),(106,1.52,.064),(154,2.27,.07)]
            for i in range(4)]


class NaturalWalk(unittest.TestCase):
    def measure(self, events):
        return assess_steps(events, 4, bounds=[(43,53),(.65,.86),(.05,.105)],
                            min_ranges=[1,.015,.004])

    def test_offsets_are_not_cycle_variation(self):
        for channel in ['tick', 'point', 'lift']:
            rows = samples()
            for i, row in enumerate(rows[2::4]):
                row[channel] = dict(tick=30+i*48, point=[i*.76,.4], lift=.063)[channel]
            with self.assertRaisesRegex(ValueError, 'paw 2'):
                self.measure(rows)

    def test_scope_and_bounds(self):
        r = self.measure(samples())
        self.assertEqual(len(r), 4)
        self.assertEqual(r[1]['ticks'], [49,47,48])
        for key, value in [('tick',True),('point',[1,2,3]),('lift',.25),('lift',float('nan')),('paw',-1)]:
            rows = samples()
            rows[5][key] = value
            with self.assertRaises(ValueError):
                self.measure(rows)
        with self.assertRaises(ValueError):
            self.measure(samples()[:8])

    def test_lag_is_positive_only_in_the_following_direction(self):
        base = [0,1,4,6,4,0,-2,-1,0,2,5,2,0,1,0,2,0,-1,0,1,2,4,7,2]
        delayed = [0,0,0] + base[:-3]
        self.assertEqual(lag_ticks(base, delayed, 5)[0], 3)
        self.assertEqual(lag_ticks(delayed, base, 5)[0], -3)
        self.assertEqual(lag_ticks(base, base, 5)[0], 0)
        for invalid in [[0]*len(base), base[:-1], base[:-1]+[float('nan')]]:
            with self.assertRaises(ValueError):
                lag_ticks(base, invalid, 5)

    def test_lateral_support_is_signed_and_covers_both_sides(self):
        from gait_variation import assess_lean
        # Per tick, lateral offsets of planted paws and shoulder and hip centres.
        rows = [([-.14, -.12], -.024, -.017), ([.14, -.14], .003, -.001),
                ([.14, .12], .026, .012), ([.12, .13, -.13], .01, .015)]
        def check(items):
            return assess_lean(items, min_each=1, minimum=.002)
        result = check(rows)
        self.assertEqual(result, dict(ticks=2, min_fore=.024, min_rear=.012))
        for modified in [([-.14, -.12], .024, -.017), ([-.14, -.12], -.024, .017),
                         ([-.14, -.12], -.024, 0), ([-.14, -.12], -.024, float('nan')),
                         ([False, -.12], -.024, -.017)]:
            with self.assertRaises(ValueError):
                check([modified] + rows[1:])
        with self.assertRaises(ValueError):
            check(rows[1:])
        with self.assertRaises(ValueError):
            assess_lean(rows, min_each=2, minimum=.002)
        with self.assertRaises(ValueError):
            assess_lean(rows, min_each=1, minimum=-.005)

    def test_skill_route(self):
        for name in ['SKILL.md','references/motion-quality.md','references/secondary-motion.md']:
            self.assertIn('quadruped-walk.md', (ROOT/name).read_text(encoding='utf8'))
        self.assertIn('gait_variation.py', (ROOT/'references/quadruped-walk.md').read_text(encoding='utf8'))
