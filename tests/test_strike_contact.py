"""Run the same public Godot helper a project copies out of the package."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get("GODOT_BIN"), "Set GODOT_BIN for the strike fixture")
class StrikeContact(unittest.TestCase):
    def test_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "project.godot").write_text("config_version=5\n")
            shutil.copyfile(ROOT/"godot-game-production/scripts/strike_contact.gd", Path(d, "strike_contact.gd"))
            shutil.copyfile(ROOT/"tests/strike_fixture.gd", Path(d, "run.gd"))
            r = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", d,
                                "--quit-after", "5", "--script", "res://run.gd"],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
            log = r.stdout.decode("utf8", errors="replace")
            self.assertEqual(r.returncode, 0, log)
            self.assertNotIn("ERROR:", log)
            self.assertIn("STRIKE_FIXTURE_OK", log)
