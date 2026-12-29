import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production"/"scripts"))


class ExposuresTest(unittest.TestCase):
    def setUp(self):
        self.plan = dict(count=5, width=8, height=4, hands=["left","right"],
                         max_change=.40, spans=[[0,4,0,.20,3],[0,4,1,.20,3]])

    def audit(self, left, right=(2,3,4,5,6), extra=b""):
        from hand_exposures import inspect
        def cell(n):
            return bytes(4)+bytes([0,0,0,255])*n+bytes((7-n)*4)
        data = b"".join(bytes(64)+(cell(a)+cell(b))*2+bytes(64) for a,b in zip(left,right))
        return inspect(self.plan, io.BytesIO(data+extra))

    def test_local_change(self):
        self.assertFalse(self.audit([2,3,4,5,6])['issues'])
        self.assertIn("pop", {x['rule'] for x in self.audit([2,2,6,6,6])['issues']})
        self.assertIn("frozen", {x['rule'] for x in self.audit([3]*5)['issues']})
        self.assertIn("short motion", {x['rule'] for x in self.audit([5,6,5,6,5])['issues']})
        self.assertIn("clipped", {x['rule'] for x in self.audit([2,3,4,5,7])['issues']})

    def test_bad_capture(self):
        for data in ([2,3], [2,3,0,5,6]):
            with self.assertRaises(ValueError):
                self.audit(data)
        with self.assertRaises(ValueError):
            self.audit([2,3,4,5,6],extra=b"X")
        for change in (dict(width=0),dict(hands=["a","a"]),dict(spans=[]),
                       dict(spans=[[0,2,1,.2,2]]),dict(max_change=float('nan')),
                       dict(spans=[[0,8,0,.2,3]]),dict(height=True)):
            with self.subTest(change=change):
                original=self.plan
                self.plan={**self.plan,**change}
                with self.assertRaises(ValueError):
                    self.audit([2,3,4,5,6])
                self.plan=original
