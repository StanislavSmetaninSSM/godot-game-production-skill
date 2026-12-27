"""Local joint-space and world-space checks for articulated gestures."""
import unittest
import importlib.util
from pathlib import Path

location = Path(__file__).resolve().parents[1]/"godot-game-production/scripts/gesture_quality.py"
spec = importlib.util.spec_from_file_location("gesture_quality",location)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
inspect_gesture = module.inspect_gesture

def sample(i=0):
    return dict(frame=i, shoulder=[0,0], elbow=[0,1], wrist=[1,1],
                knuckle=[1.5,1], palm=[1.25,1], normal=[0,-1], target=[1.25,.8])

class Gesture(unittest.TestCase):
    def assess(self, rows, **options):
        return inspect_gesture(rows,count=2,lengths=[1.,1.,.5],tolerance=.01,
                               bend=(12,148),wrist_limit=38,**options)

    def test_contact_and_geometry(self):
        kw=dict(holds=[(0,1)],up=[0,-1],hover=(.16,.24),lateral=.04)
        self.assertTrue(self.assess([sample(),sample(1)],**kw)['ok'])
        for name,value,key in [('elbow',[0,1.25],'length'),('normal',[0,1],'palm'),
                               ('knuckle',[1,.5],'wrist'),('target',[1.55,.8],'target'),
                               ('wrist',[-1,1],'flip'),('wrist',[0,2],'bend')]:
            b=sample(1)
            b[name]=value
            if key=='flip':b['knuckle']=[-1.5,1]
            self.assertIn(key,self.assess([sample(),b],**kw)['failures'])
    def test_incomplete(self):
        for rows in ([],[sample()],[sample(),sample()],[sample(),dict(sample(1),palm=[float("nan"),0])]):
            with self.assertRaises(ValueError):self.assess(rows)
    def test_depth(self):
        rows=[sample(),sample(1)]
        for row in rows:
            for k in row:
                if k!='frame':row[k].append(0.)
        self.assertTrue(self.assess(rows)['ok'])
        rows[1]['wrist'][2]=.45
        self.assertIn('length',self.assess(rows)['failures'])


class Turn(unittest.TestCase):
    def shot(self):
        # Values in a shared drawing plane, x along the shoulder line.
        return [dict(frame=i, shoulders=[[u-5,0],[u+5,0]], chest=[2*u,1],
                     hips=[[-4,10],[4,10]], belt=[.7*u,10])
                for i,u in enumerate([0.,1.,2.,2.,1.,0.])]

    def assess(self, rows, **kw):
        opts=dict(count=6, reaches=[(0,2,3,5)], direction=1, chest_min=.16,
                  belt_min=.07, lead_min=.18, recovery=.04)
        return module.inspect_body_turn(rows,**{**opts,**kw})

    def test_working_side_and_return(self):
        self.assertTrue(self.assess(self.shot())['ok'])
        self.assertEqual(self.assess(self.shot(),direction=-1)['failures'],
                         dict(chest=2,belt=2,lead=2))
        for key,rule in [('chest','chest'),('belt','belt'),('shoulders','lead')]:
            rows=self.shot()
            rows[3][key]=rows[0][key]
            self.assertEqual(self.assess(rows)['failures'][rule],3)
        rows=self.shot()
        rows[-1]=dict(rows[2],frame=5)
        self.assertEqual(self.assess(rows)['failures']['recovery'],5)

    def test_scale_translate_and_roll_cannot_fake_turn(self):
        def transform(p):
            return [30.-p[1]*2.,15.+p[0]*2.]
        rows=self.shot()
        for i in (2,3):
            for key in ('shoulders','hips'):
                rows[i][key]=[transform(p) for p in rows[0][key]]
            for key in ('chest','belt'):
                rows[i][key]=transform(rows[0][key])
        self.assertEqual(self.assess(rows)['failures'],dict(chest=2,belt=2,lead=2))

    def test_invalid_and_missing_landmarks(self):
        for change in (dict(frame=0),dict(hips=[[0,0]]*2),dict(chest=[float('inf'),2]),
                       dict(shoulders=[]),dict(belt=[0,0,1])):
            rows=self.shot()
            rows[1].update(change)
            with self.assertRaises(ValueError):self.assess(rows)
        for change in (dict(count=5),dict(direction=0),dict(chest_min=0),dict(reaches=[]),dict(reaches=iter(())),
                       dict(reaches=[(0,2,1,5)]),dict(reaches=[(0,1,3,6)])):
            with self.assertRaises(ValueError):self.assess(self.shot(),**change)
