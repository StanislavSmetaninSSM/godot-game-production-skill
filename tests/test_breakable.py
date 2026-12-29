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


class Breakable(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "requires Godot 4")
    def test_state(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "project.godot").write_text("config_version=5\n")
            shutil.copy(SCRIPTS / "breakable.gd", root)
            shutil.copy(HERE / "breakable_probe.gd", root)
            run = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", d,
                                  "--script", "res://breakable_probe.gd"],
                                 capture_output=True, text=True, timeout=20)
            self.assertEqual(run.returncode, 0, run.stderr + run.stdout[-500:])
            self.assertNotIn("ERROR", run.stderr)
            self.assertIn("PASS", run.stdout)

    def test_trace(self):
        from break_trace import inspect
        plan = dict(cap=3, objects={"pane": 5.0}, ticks=10)
        phases = ["blocked", "weak", "away", "glance", "break", "same", "repeat", "cross", "neighbor", "settled"]
        rows = [dict(id="pane", event=e, tick=t, normal=j, hits=int(t >= 4),
                     blocked=e in ("blocked", "weak", "away", "glance", "neighbor"))
                for t, e, j in zip([0, 1, 2, 3, 4, 4, 5, 6, 7, 9], phases, [0, 4, -8, 0, 5, 9, 10, 0, 0, 0])]
        data = dict(events=rows, active=[0]*4+[3, 2, 1, 0, 0, 0])
        self.assertEqual(inspect(plan, data)["issues"], [])
        for i, key, value in [(4, "blocked", None), (5, "blocked", 0),
                              (6, "hits", 2), (1, "normal", 5), (4, "normal", 4.99),
                              (5, "tick", 5), (3, "normal", float("nan")),
                              (7, "blocked", True), (8, "blocked", False), (7, "tick", 4),
                              (2, "normal", 10), (1, "hits", True), (0, "blocked", 1)]:
            with self.subTest(i=i, key=key):
                bad = [r.copy() for r in rows]
                bad[i][key] = value
                self.assertTrue(inspect(plan, dict(data, events=bad))["issues"])
        for bad in [[], rows[:-1], rows[:1]+rows[2:], rows+rows, rows[::-1],
                    [dict(rows[0], id=[])]+rows[1:], [dict(rows[0], normal=10**400)]+rows[1:]]:
            self.assertTrue(inspect(plan, dict(data, events=bad))["issues"])
        for bad in [[], [0]*10, [0]*9+[1], [0]*4+[4]+[0]*5, [0]*4+[2]+[0]*4, [0]*4+[True]+[0]*5,
                    [0, 2, 0, 0, 3, 1, 0, 0, 0, 0], [0]*4+[3, 0, 2]+[0]*3]:
            self.assertTrue(inspect(plan, dict(data, active=bad))["issues"])
        for bad in [dict(plan, cap=-1), dict(plan, objects={}), dict(plan, objects={"pane": 0})]:
            with self.assertRaises(ValueError):
                inspect(bad, data)
        self.assertTrue(inspect(dict(plan, objects={"pane": 5, "other": 6}), data)["issues"])
        simultaneous = dict(data, events=rows+[dict(r, id="copy") for r in rows])
        self.assertTrue(inspect(dict(plan, objects={"pane": 5, "copy": 5}), simultaneous)["issues"])
