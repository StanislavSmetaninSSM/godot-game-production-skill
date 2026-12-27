"""Exercise the optional Godot window placement helper in isolation."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get("GODOT_BIN"), "Set GODOT_BIN for window placement")
class WindowPlacement(unittest.TestCase):
    def test_choose(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "project.godot").write_text("config_version=5\n")
            script = ROOT / "godot-game-production/scripts/window_placement.gd"
            shutil.copyfile(script, Path(d, script.name))
            shutil.copyfile(ROOT / "tests/placement_fixture.gd", Path(d, "run.gd"))
            r = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", d,
                                "--quit-after", "5", "--script", "res://run.gd"],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
            log = r.stdout.decode("utf8", errors="replace")
            self.assertEqual(r.returncode, 0, log)
            self.assertNotIn("ERROR:", log)
            self.assertIn("PLACEMENT_OK", log)
