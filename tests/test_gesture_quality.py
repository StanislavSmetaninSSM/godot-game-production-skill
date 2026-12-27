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
