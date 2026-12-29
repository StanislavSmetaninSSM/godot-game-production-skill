import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))
from open_turn_2d import assess


class OpenTurnTests(unittest.TestCase):
    def setUp(self):
        self.plan = dict(ticks=10, turns=[[0,4,"reveal"],[5,9,"hide"]],
                         min_height=6, max_step=.32, max_drift=.08,
                         max_travel=1., min_core=2, min_partials=2)
        self.rows=[]
        for i in range(10):
            j=min(i,9-i)
            self.rows.append(dict(tick=i,lids=[1,1],height=7,center=[20-j*.7,12],
                                  near_core=4,far_core=2 if j>1 else 0,far_area=j*50))

    def rules(self):
        return {r["rule"] for r in assess(self.plan,self.rows)["issues"]}

    def test_reversible(self):
        self.assertFalse(self.rules())

    def test_hidden_blink(self):
        self.rows[1]["lids"]=[1,0]
        self.assertIn("blink",self.rules())

    def test_printed_squint(self):
        self.rows[6]["height"]=3
        self.assertIn("aperture",self.rules())

    def test_cut(self):
        for row in self.rows[:4]:
            row["far_area"]=0
        self.assertTrue({"cut","partials"}<=self.rules())

    def test_reverse_pop(self):
        self.rows[7]["far_area"]=195
        self.assertIn("reverse",self.rules())

    def test_orphan(self):
        self.rows[9]["far_area"]=12
        self.assertIn("residue",self.rules())

    def test_missing_core(self):
        self.rows[0]["near_core"]=0
        self.rows[4]["far_core"]=0
        self.assertTrue({"near","far"}<=self.rules())

    def test_teleport(self):
        self.rows[2]["center"]=[11.,12.]
        self.assertIn("travel",self.rules())

    def test_no_far(self):
        for row in self.rows: row["far_area"]=0
        self.assertIn("missing",self.rules())

    def test_bad_trace(self):
        for key,value in [("height",float("nan")),("center",[None]),("tick",8),("far_area",-3)]:
            rows=copy.deepcopy(self.rows)
            rows[2][key]=value
            with self.assertRaises(ValueError):
                assess(self.plan,rows)

    def test_missing_reverse(self):
        self.plan["turns"].pop()
        with self.assertRaises(ValueError):
            self.rules()