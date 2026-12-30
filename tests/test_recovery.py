import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class Recovery(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "requires Godot 4")
    def test_cast_and_owner(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "project.godot").write_text("config_version=5\n")
            shutil.copy(HERE.parent / "godot-game-production/scripts/recovery.gd", root)
            shutil.copy(HERE / "recovery_probe.gd", root)
            run = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--quit-after", "60", "--path", d,
                                  "--script", "res://recovery_probe.gd"],
                                 capture_output=True, text=True, timeout=15)
            self.assertEqual(run.returncode, 0, run.stderr + run.stdout[-500:])
            self.assertNotIn("ERROR", run.stderr)
            self.assertIn("RECOVERY PASS", run.stdout)
