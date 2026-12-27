"""Reference measurements must be tied to the same physical pose."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'godot-game-production'/'scripts'))
from reference_views import compare


class ProjectionTest(unittest.TestCase):
    def setUp(self):
        self.a = dict(id='front', axes=['+x','-z'], origin=[100,200], scale=200,
                      points={'tip':[80,30],'sole':[65,200]})
        self.b = dict(id='side', axes=['+y','-z'], origin=[0,400], scale=400,
                      points={'tip':[120,60],'sole':[110,400]})
        self.item = dict(pose='rest', views=[self.a, self.b], checks=[
            ['tip','front','side','z',.01],['sole','front','side','z',.025]])

    def test_scaled_shared_axis(self):
        self.assertEqual(compare(self.item)['conflicts'], [])
        self.b['points']['tip'][1] += 9
        self.assertEqual(compare(self.item)['conflicts'], [0])

    def test_missing_or_repeated(self):
        del self.b['points']['sole']
        with self.assertRaises(ValueError):
            compare(self.item)
        self.setUp()
        self.b['id']='front'
        with self.assertRaises(ValueError):
            compare(self.item)
        self.setUp()
        self.item['checks']*=2
        with self.assertRaises(ValueError):
            compare(self.item)

    def test_partial_or_unknown_measurements(self):
        for value in (['tip','front','front','z',.1],['tip','front','side','x',.1],
                      ['tip','front','side','z',-1],['','','','z',1]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                compare(dict(self.item,checks=[value]))

    def test_bad_calibration(self):
        for key,value in [('scale',0),('scale',True),('scale',float('nan')),('axes',['-z','+z']),
                          ('origin',[0,None]),('axes',['x','-z']),('points',{})]:
            self.setUp()
            self.a[key]=value
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare(self.item)
        for key,value in [('pose',''),('checks',[]),('views',[self.b])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare(dict(self.item,**{key:value}))

    def test_opposite_handedness_and_inclusive_boundary(self):
        self.b['axes']=['+y','+z']
        self.b['points']['tip'][1]=740
        self.b['points']['sole'][1]=390
        self.assertEqual(compare(self.item)['conflicts'], [])
        self.b['points']['tip'][1]=float('inf')
        with self.assertRaises(ValueError):
            compare(self.item)

    def test_design_guide_before_modeling(self):
        from argparse import Namespace
        from workflow_3d import plan
        for kind in ('creature', 'vehicle', 'character', 'prop', 'plant'):
            _, order = plan(Namespace(action='build', subjects=[kind], reference=True, export=False))
            self.assertEqual(order['design'], ['design', 'reference-views', 'inspection'])
        _, order = plan(Namespace(action='review',subjects=[], reference=False, export=False))
        self.assertNotIn('design', order)
