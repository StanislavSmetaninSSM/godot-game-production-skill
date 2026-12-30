import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class WaterTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "set GODOT_BIN for the Godot 4 trial")
    def test_force_and_events(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/"project.godot").write_text("config_version=5\n")
            shutil.copy(HERE.parent / "godot-game-production/scripts/water_contact.gd", root)
            shutil.copy(HERE / "water_probe.gd", root)
            result = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", d,
                                     "--quit-after", "60", "--script", "res://water_probe.gd"],
                                    text=True, capture_output=True, timeout=25)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("ERROR", result.stderr)
            self.assertIn("WATER PASS", result.stdout)
