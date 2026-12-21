"""Regression tests for the Godot 4.7 transition helper and its independent audit."""
import copy
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "godot-game-production/scripts"
GODOT = os.environ.get("GODOT_BIN")


class Transitions(unittest.TestCase):
    @unittest.skipUnless(GODOT, "requires GODOT_BIN")
    def test_driver(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "project.godot").write_text("config_version=5\n")
            code = TOOLS / "transition_2d.gd"
            self.assertTrue(code.exists(), "missing persistent transition driver")
            shutil.copy(code, project)
            shutil.copy(ROOT / "tests/transition_2d_fixture.gd", project / "case.gd")
            proc = subprocess.run([GODOT, "--headless", "--path", str(project),
                                   "--script", "res://case.gd", "--quit-after", "90"],
                                  capture_output=True, timeout=40)
            log = (proc.stdout + proc.stderr).decode(errors="replace")
            self.assertEqual(proc.returncode, 0, log[-1200:])
            self.assertNotIn("ERROR:", log, log[-1200:])
            self.assertIn("TRANSITIONS_COMPLETE", log)

    def test_audit(self):
        src = TOOLS / "transition_check.py"
        self.assertTrue(src.exists(), "missing transition audit")
        spec = importlib.util.spec_from_file_location("audit", src)
        audit = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(audit)
        rows, commands = [], []
        states = ["idle","walk","launch","cut","fall","land","walk","walk"]
        for k, state in enumerate(states):
            cmd = [1, False, k == 2]
            commands.append(cmd)
            x = k * 2
            rows.append(dict(tick=k, command=cmd, floor=k not in (2,3,4),
                             dx=0 if k==0 else 2, vy=[0,0,-200,-90,80,0,0,0][k],
                             phase=[0,.02,.02,.02,.02,.02,.04,.06][k], facing=1,
                             state=state, launch=k==2, cut=k==3, land=k==5, root=[x,0],
                             joints=[x, -92+k, x, -185+k, x,0,x+4,0,x+8,-95,x-9,-100]))
        events = {"launch":[2], "cut":[3], "land":[5]}

        def check(t):
            return audit.check(t, commands, 100, 220, events)

        self.assertEqual(check(rows)["ticks"], 8)
        for k, key, value in [(1,"phase",0),(4,"command",[0,False,False]),(5,"land",False),
                              (2,"facing",-1),(4,"launch",True),(4,"state","idle"),
                              (7,"joints",[]),(5,"vy",float("nan")),(3,"dx",0)]:
            bad = copy.deepcopy(rows)
            bad[k][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(bad)
        with self.assertRaises(ValueError):
            check(rows[:-1])
        for amount in (0, 80):
            bad = copy.deepcopy(rows)
            bad[4]["joints"] = [x+2+amount if i%2==0 else x
                                for i,x in enumerate(bad[3]["joints"])]
            with self.assertRaises(ValueError):
                check(bad)
        draws = [[100+round(i*1e6/60),i%8,rows[i%8]["joints"]] for i in range(25)]
        self.assertEqual(len(audit.display(draws, rows)), 3)
        for change in ("drop","terminal","clock","pose"):
            d = copy.deepcopy(draws)
            if change=="drop": d.pop(7)
            if change=="terminal": d[-1][1]=1
            if change=="clock": d[12][0]=d[11][0]
            if change=="pose": d[0][2][0]+=3
            with self.assertRaises(ValueError):
                audit.display(d,rows)
