import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production" / "scripts"))


class DrawnGripTest(unittest.TestCase):
    def fixture(self):
        plan = dict(count=7, max_step=20, max_turn=78, socket_tolerance=1.5,
                    min_forearm=15, max_pair_step=0.6, hands=["near","far"],
                    holds=[[2,4,0,"rail"],[3,4,1,"rail"]])
        def hand(k, i):
            c = [0,.5,1,1,1,.5,0][k]
            return dict(arm=[0,0,20,25+i,45,15,56,14], ink=0.1+i*.05,
                        layers=[2,3,4], miss=0, closed=c,
                        art=("near" if i==0 else "far"), grip="rail",
                        exposed=c, folds=0.2, seated=True)
        return plan, [dict(tick=k, drawn=[hand(k,i) for i in range(2)]) for k in range(7)]

    def test_drawing_gate(self):
        from drawn_grip import inspect
        plan, rows = self.fixture()
        self.assertEqual(inspect(plan, rows)["issues"], [])
        for key, value, reason in [
            ("arm", [0,0,70,20,45,15,56,14], "wrist reversal"),
            ("arm", [0,0,44,15,45,15,56,14], "collapsed forearm"),
            ("layers", [4,3,5], "flat grip"),
            ("closed", .3, "open hand"),
            ("seated", False, "unseated"),
            ("art", "near", "wrong view"),
            ("grip", "knob", "wrong contact"),
            ("miss", 4, "socket miss"),
            ("exposed", 0., "drawing jump"),
            ("ink", .95, "seam jump"),
            ("folds", .95, "fold jump")]:
            with self.subTest(key=key, reason=reason):
                bad = copy.deepcopy(rows)
                bad[3]["drawn"][1][key] = value
                self.assertIn(reason, {v["rule"] for v in inspect(plan,bad)["issues"]})
        for broken in (rows[:-1], rows[::-1], [{}]*7):
            with self.assertRaises((ValueError, KeyError)):
                inspect(plan,broken)
        rows[2]["drawn"][0]["arm"][1]=float("nan")
        with self.assertRaises(ValueError):
            inspect(plan,rows)

    def test_invalid_schedule(self):
        from drawn_grip import inspect
        plan, rows = self.fixture()
        for patch in (dict(holds=[]),dict(holds=[[7,9,0,"rail"]]),dict(max_turn=181),
                      dict(holds=[[1,2,0,"rail"],[2,3,0,"knob"]]),dict(max_step=0)):
            with self.subTest(patch=patch):
                with self.assertRaises(ValueError):
                    inspect(dict(plan,**patch),rows)
