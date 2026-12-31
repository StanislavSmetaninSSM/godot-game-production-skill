import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))
from shadow_motion import measure_strip

class SweepTests(unittest.TestCase):
    def setUp(self):
        self.ticks = np.arange(100, 161)
        self.x = 42 + 20 * np.cos(np.linspace(0, 2*np.pi, 61))
        self.expected = np.stack((self.x-8,self.x+8),axis=1)
        self.lit = np.full((61,5,90), 160.)
        self.frames = self.cast(self.x)

    def cast(self, x):
        edge=np.abs(np.arange(90)-x[:,None,None])
        return self.lit - 92*np.clip(4.5-.5*edge,0,1)

    def run_strip(self, **override):
        return measure_strip(**dict(dict(ticks=self.ticks,shadow=self.frames,
            clear=self.lit,edges=self.expected),**override))

    def test_motion_and_return(self):
        self.assertTrue(self.run_strip()['stable'])
        self.assertLess(self.run_strip()['p95_jitter_px'],.25)

    def test_local_ripple_and_flash(self):
        ripple=self.frames.copy()
        ripple[:,1]=self.cast(self.x+1.5*(-1)**self.ticks)[:,1]
        self.assertFalse(self.run_strip(shadow=ripple)['stable'])
        self.frames[20]+=28
        self.assertFalse(self.run_strip()['stable'])

    def test_bad_motion(self):
        for shift in (1.5*(-1)**self.ticks, np.where(self.ticks==123,2.,0.)):
            self.assertFalse(self.run_strip(shadow=self.cast(self.x+shift))['stable'])
        for shadow in (self.lit,self.cast(self.x*0+42),self.frames[::-1]*0):
            with self.assertRaises(ValueError):
                self.run_strip(shadow=shadow)

    def test_invalid_series(self):
        for key,value in [('ticks',self.ticks//2),('ticks',self.ticks+.5),
                          ('edges',self.expected*0),('clear',self.lit[:44]),
                          ('shadow',np.full(self.lit.shape,np.nan)),('clear',self.lit*0)]:
            with self.assertRaises(ValueError):self.run_strip(**{key:value})

    def test_frozen_and_wrong_prediction(self):
        with self.assertRaises(ValueError):
            self.run_strip(edges=np.tile([34,50],(61,1)))
        self.assertFalse(self.run_strip(edges=self.expected+4)['stable'])
