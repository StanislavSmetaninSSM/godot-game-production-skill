import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "godot-game-production" / "scripts"
sys.path.insert(0, str(SCRIPTS))


class RelayTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "set GODOT_BIN for 2D and 3D ownership trials")
    def test_godot_trials(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "project.godot").write_text("config_version=5\n")
            shutil.copy(SCRIPTS / "prop_transfer.gd", root)
            shutil.copy(HERE / "prop_transfer_probe.gd", root)
            run = subprocess.run([os.environ["GODOT_BIN"],"--headless","--path",d,"--script",
                                  "res://prop_transfer_probe.gd"],capture_output=True,text=True,timeout=30)
            self.assertEqual(run.returncode, 0, run.stderr+run.stdout[-700:])
            self.assertNotIn("ERROR",run.stderr)
            self.assertEqual(json.loads(run.stdout.strip().splitlines()[-1]),dict(trials=72,failures=[]))

    def test_contact_gate(self):
        from prop_contacts import inspect
        plan = dict(count=15, events=[[8,"sender"],[10,"receiver"],[12,"shelf"]],
                    lock=[[7,10,0],[9,13,1]], door=[0,1], abort=[2], loss=[4], respawn=[6],
                    recovery=[3,5,14], tolerance=.006, max_step=.03, max_elbow_step=.036)
        rows = []
        for i,h in enumerate(["rack"]*4+[""]*2+["rack"]*2+["sender"]*2+["receiver"]*2+["shelf"]*3):
            uid = 1 if i < 4 else (2 if i >= 6 else 0)
            rows.append(dict(tick=i, holder=h, uid=uid, copies=int(bool(uid)),
                     pos=[min(12,max(i,8))*.01,0,0] if uid else [], grip=[[0.,0.],[0.,0.]],
                     curl=[[1.,1.],[1.,1.]] if 7<=i<14 else [[0.,0.],[0.,0.]],
                     arms=[[.42,.34,.33,.1,.1,.2] for _ in range(4)],
                     knob=0., hinge=0., opening=min(i,1)*1.75, resting=i in (3,5,14),
                     event={2:"cancel",4:"loss",8:"sender",10:"receiver",12:"shelf"}.get(i,"")))
        for row in rows[:2]:
            row["curl"][0][0] = 1.0
        self.assertFalse(inspect(plan,rows)["issues"])
        for t, field, wrong in [(8,"grip",[[0,.04],[0,0]]),(1,"knob",.06),(1,"hinge",.04),
                                (4,"copies",1),(9,"holder","receiver"),(12,"uid",5),(10,"pos",[.7,0,0]),
                                (10,"curl",[[1,1],[0,1]]),(14,"resting",False),(10,"event",""),
                                (11,"copies",2),(1,"opening",0),(0,"opening",-2),
                                (0,"curl",[[.1,0],[0,0]]),(1,"curl",[[.88,0],[0,0]]),(3,"pos",[.1,0,0]),
                                (3,"arms",[[.42,.34,.33,.4,.1,.2]]*4),
                                (6,"arms",[[.84,.34,.33,.1,.1,.2]]*4)]:
            with self.subTest(field=field):
                bad = [dict(r) for r in rows]
                bad[t][field] = wrong
                self.assertTrue(inspect(plan,bad)["issues"])
        self.assertTrue(inspect(dict(plan, door_hand=[0,1]),rows)["issues"])
        with self.assertRaises(ValueError):
            inspect(dict(plan, door_hand=[0,2]),rows)
        stationary = [dict(row, pos=([.08,0,0] if row["uid"] else [])) for row in rows]
        self.assertTrue(inspect(plan, stationary)["issues"])
        with self.assertRaises(ValueError):
            inspect(dict(plan, recovery=[14]), rows)
        with self.assertRaises(ValueError):
            inspect(dict(plan, loss=[2], abort=[4], respawn=[6], recovery=[3,5,14]), rows)
        for early in [5,7]:
            bad = [dict(r) for r in rows]
            index = 5 if early == 5 else 6
            bad[index].update({k:rows[early+1 if early == 5 else 5][k]
                               for k in ("holder","uid","copies","pos")})
            self.assertTrue(inspect(plan,bad)["issues"])
        with self.assertRaises(ValueError):
            inspect(plan,rows[:-1])
        rows[4]["grip"][0][1] = float("nan")
        with self.assertRaises(ValueError):
            inspect(plan,rows)
