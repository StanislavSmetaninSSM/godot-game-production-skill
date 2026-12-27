"""Independent anatomical, surface and timing contracts for 3D equipment."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production"/"scripts"))
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    import equipment as eq


@unittest.skipIf(np is None, "Requires NumPy")
class Equipment(unittest.TestCase):
    def setUp(self):
        self.ticks = [90, 91, 92, 93]
        self.window = dict(first=90, count=4)

    def track(self, x, y, z):
        return np.tile([float(x), y, z], (4, 1))

    def hand(self):
        p = self.track
        return dict(self.window, elbow=p(0, 3, 0), wrist=p(0, 2, 0),
                    palm=p(0, 1, 0), handle=p(0, 1, 0), tip=p(0, 1, 8),
                    index=p(0, 1, .3), little=p(0, 1, -.3), edge=p(1, 0, 0),
                    aim=p(0, 0, 1), edge_goal=p(1, 0, 0), floor=p(0, 0, 0),
                    up=p(0, 2, 0), order="forward", min_order=.2, min_height=.4,
                    max_bend=20, max_gap=.03, max_aim=12, max_edge=15)

    def test_mirrored_hand_in_motion_and_reverse(self):
        a = self.hand()
        delta = np.arange(4)[:, None]*[1., 2., -3.]
        for key in ('elbow','wrist','palm','handle','index','little','tip','floor'):
            a[key] += delta
        for side in [1, -1]:
            a['edge'] = a['edge_goal'] = self.track(side, 0, 0)
            self.assertTrue(eq.grip(self.ticks, **a)['clear'])
        a['index'], a['little'] = a['little'], a['index']
        self.assertFalse(eq.grip(self.ticks, **a)['clear'])
        a['order'] = 'reverse'
        self.assertTrue(eq.grip(self.ticks, **a)['clear'])

    def test_constant_socket_can_still_be_wrong(self):
        a = self.hand()
        a['elbow'][0] = [1., 2., 0.]
        a['index'][1:3, 2] = -.9
        a['edge'][-1] *= -1
        r = eq.grip(self.ticks, **a)
        self.assertFalse(r['clear'])
        self.assertEqual(r['gap']['value'], 0)
        self.assertEqual(r['bend_deg']['tick'], 90)
        self.assertEqual(r['order']['spans'], [(91, 92)])
        self.assertEqual(r['edge_deg']['spans'], [(93, 93)])

    def test_tip_contact_and_aim_are_distinct(self):
        a = self.hand()
        a['floor'][0, 1] = 1.1
        a['handle'][1, 0] = .1
        a['tip'][2] = [0., 1., -8.]
        r = eq.grip(self.ticks, **a)
        for name, t in [('height', 90), ('gap', 91), ('aim_deg', 92)]:
            self.assertEqual(r[name]['spans'], [(t, t)])

    def test_parallel_edge_degenerate_arm_and_bad_limits(self):
        for key, val in [('order', 'auto'), ('min_order', 0), ('max_gap', -1),
                         ('max_edge', 181), ('max_bend', True), ('min_height', np.nan),
                         ('up', self.track(0, 0, 0)), ('palm', self.track(0, 2, 0)),
                         ('edge', self.track(0, 0, 1)), ('aim', self.track(1, 0, 0))]:
            a = self.hand()
            a[key] = val
            with self.subTest(key=key), self.assertRaises(ValueError):
                eq.grip(self.ticks, **a)

    def test_missing_or_coerced_samples(self):
        for ticks in [[90, 91, 92], [90, 92, 91, 93], [90, 91, 91, 93],
                      [90, 91, 92, 93, 94], [90., 91., 92., 93.]]:
            with self.assertRaises(ValueError):
                eq.grip(ticks, **self.hand())
        for val in [[[0, False, 1]]*4, [[1, 2, np.inf]]*4, [[1, 2, 3]]*3,
                    np.ma.array(self.track(0, 1, 0), mask=True)]:
            a = self.hand()
            a['handle'] = val
            with self.assertRaises(ValueError):
                eq.grip(self.ticks, **a)

    def surfaces(self):
        base = np.stack([self.track(0, 0, 0), self.track(4, 0, 0)], axis=1)
        return dict(self.window, sites=['shoulder', 'braid'], inner=base,
                    outer=base + [0., .3, 0.], normal=base*0 + [0., 3., 0.],
                    min_gap=.1, max_gap=.4, max_slide=.2)

    def test_fold_can_hide_outside_armour_and_trim_can_float(self):
        a = self.surfaces()
        a['outer'][0, 1, 1] = -.1
        a['outer'][2:, 0, 1] = .8
        a['outer'][1, 1, 2] = .21
        r = eq.layer(self.ticks, **a)
        self.assertEqual((r['inside']['site'], r['inside']['tick']), ('braid', 90))
        self.assertEqual(r['outside']['spans'], [(92, 93)])
        self.assertEqual(r['slide']['spans'], [(91, 91)])
        a['inner'] = a['inner'] - [0, 1, 0]
        a.update(max_gap=2, max_slide=1)
        self.assertTrue(eq.layer(self.ticks, **a)['clear'])

    def test_nested_placeholder_cannot_turn_into_a_contact(self):
        a = self.surfaces()
        placeholder = list(a['outer'])
        placeholder[1] = np.zeros((2, 3), dtype=bool)
        a['outer'] = placeholder
        with self.assertRaises(ValueError):
            eq.layer(self.ticks, **a)

    def test_moving_outward_direction(self):
        a = self.surfaces()
        for key in ('outer', 'inner', 'normal'):
            a[key][2:] *= [1., -1., -1.]
        self.assertTrue(eq.layer(self.ticks, **a)['clear'])
        a['normal'][2] = 0
        with self.assertRaises(ValueError):
            eq.layer(self.ticks, **a)

    def test_missing_site_and_inverted_range(self):
        for key, val in [('sites', ['one']), ('sites', ['a','a']), ('sites', ['a','']),
                         ('sites', 'xy'), ('max_gap', .05), ('min_gap', -1)]:
            a = self.surfaces()
            a[key] = val
            with self.assertRaises(ValueError):
                eq.layer(self.ticks, **a)

    def test_second_triangle_only_and_flattened_patch(self):
        quads = np.tile([[0.,0,0],[1,0,0],[1,1,0],[0,1,0]], (4,2,1,1))
        normals = np.tile([0.,0,1], (4,2,1))
        args = dict(self.window, sites=['left', 'right'], quads=quads, normal=normals,
                    min_area=.1)
        self.assertTrue(eq.patches(self.ticks, **args)['clear'])
        quads[-1,1,2] = [.2,.2,0]
        quads[0,0,2] = [.5,.5,0]
        r = eq.patches(self.ticks, **args)
        self.assertFalse(r['clear'])
        self.assertEqual(r['area']['site'], 'right')
        self.assertEqual(r['area']['tick'], 93)
        self.assertEqual(r['area']['spans'], [(90,90), (93,93)])
        args['min_area'] = 0
        with self.assertRaises(ValueError):
            eq.patches(self.ticks, **args)

    def test_attachment_not_an_average(self):
        a = self.surfaces()
        a['outer'][0,0] = a['inner'][0,0]
        a['outer'][2,1,2] += .5
        r = eq.joins(self.ticks, **self.window, sites=a['sites'], parent=a['inner'],
                     child=a['outer'], max_gap=.31)
        self.assertEqual(r['gap']['spans'], [(92,92)])
        self.assertEqual(r['gap']['site'], 'braid')
        with self.assertRaises(ValueError):
            eq.joins(self.ticks, **self.window, sites=a['sites'], parent=a['inner'][:,0],
                     child=a['outer'], max_gap=.31)


if __name__ == "__main__":
    unittest.main()
