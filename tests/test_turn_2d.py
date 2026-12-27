from pathlib import Path
import copy
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "godot-game-production"
sys.path.insert(0, str(ROOT / "scripts"))
from turn_2d import inspect_arc, inspect_curl


class Turning(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(tick=k, head=k//2, foot=k//3, locks=[
                [5*k, 100, 245, 6*k, 213], [5*k+10, 93, 247, 5*k+8, 210]])
            for k in range(9)]
        self.views = dict(head=list(range(5)), foot=[0, 1, 2])

    def check(self):
        return inspect_arc(self.rows, 0, 8, self.views, locks=2, max_tip_step=3., min_alpha=220)

    def test_order_in_both_directions_and_hold(self):
        self.assertEqual(self.check()['views'], {'head': 5, 'foot': 3})
        self.views['head'].reverse()
        for row in self.rows:
            row['head'] = 4 - row['head']
        self.assertEqual(self.check()['max_tip_step'], 1.)

    def test_rigid_turn_and_jump_with_moving_hair(self):
        for views in [[0]*8+[4], [0,1,2,1,2,3,3,4,4], [0,1,2,2,2,2,3,3,3]]:
            for row, v in zip(self.rows, views):
                row['head'] = v
            with self.assertRaisesRegex(ValueError, 'head'):
                self.check()

    def test_missing_or_hidden_root_or_jumping_end(self):
        original = copy.deepcopy(self.rows)
        for value in [[], original[4]['locks'][:1]]:
            self.rows = copy.deepcopy(original)
            self.rows[4]['locks'] = value
            with self.assertRaisesRegex(ValueError, 'missing hair'):
                self.check()
        self.rows = copy.deepcopy(original)
        self.rows[4]['locks'][1][2] = 2
        with self.assertRaisesRegex(ValueError, 'detached root 1'):
            self.check()
        self.rows = copy.deepcopy(original)
        self.rows[4]['locks'][1][3] += 20
        with self.assertRaisesRegex(ValueError, 'tip 1 jumped'):
            self.check()

    def test_authored_curl_requires_shape_taper_and_paint(self):
        def check(data):
            return inspect_curl(data, min_swing=.3, max_tip_ratio=.45, min_contrast=15)
        sections = [[0,10,43],[4,9,38],[-5,7,40],[4,5,30],[0,3,25]]
        self.assertEqual(check(sections)['tip_ratio'], .3)
        with self.assertRaisesRegex(ValueError, 'straight'):
            check([[2*i, w, c] for i, (_, w, c) in enumerate(sections)])
        with self.assertRaisesRegex(ValueError, 'taper'):
            check([[x, 10, c] for x, _, c in sections])
        with self.assertRaisesRegex(ValueError, 'paint'):
            check([[x, w, 0] for x, w, _ in sections])
        for invalid in [[], sections[:3], sections + [[0,0,45]], [[0,10,float('nan')]]*6]:
            with self.assertRaises(ValueError):
                check(invalid)

    def test_invalid_trace_does_not_pass(self):
        for field, value in [('tick', 9), ('head', None), ('foot', True), ('locks', None)]:
            old = self.rows[5][field]
            self.rows[5][field] = value
            with self.assertRaises(ValueError):
                self.check()
            self.rows[5][field] = old
        self.rows[3]['locks'][0][0] = float('nan')
        with self.assertRaises(ValueError):
            self.check()

    def test_insufficient_or_duplicate_views(self):
        for views in [[], [0,4], [0,1,1,4]]:
            self.views['head'] = views
            with self.assertRaises(ValueError):
                self.check()

    def test_held_profile_followed_by_rushed_but_ordered_turn(self):
        def check():
            return inspect_arc(self.rows, 0, 8, self.views, max_exposure=3)
        self.assertEqual(check()['longest_exposure'], dict(head=2, foot=3))
        for i, h in enumerate([0,0,0,0,0,1,2,3,4]):
            self.rows[i]['head'] = h
        with self.assertRaisesRegex(ValueError, 'head'):
            check()
        with self.assertRaises(ValueError):
            inspect_arc(self.rows, 0, 8, self.views, max_exposure=True)

    def test_skill_dispatch(self):
        for f in ['SKILL.md','references/2d-body-motion.md','references/secondary-motion.md',
                  'references/2d-transitions.md']:
            self.assertIn('2d-turns-and-hair.md', (ROOT/f).read_text(encoding='utf8'))
        self.assertIn('inspect_arc', (ROOT/'references/2d-turns-and-hair.md').read_text(encoding='utf8'))
