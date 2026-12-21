"""Run the two-link contract on real Godot nodes without a display."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENGINE = os.environ.get("GODOT_BIN")


@unittest.skipUnless(ENGINE, "requires GODOT_BIN")
class Rig2D(unittest.TestCase):
    def test_bends_reach_and_contact_loss(self):
        source = ROOT / "godot-game-production/scripts/limb_2d.gd"
        self.assertTrue(source.is_file(), "missing 2D limb solver")
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "project.godot").write_text("config_version=5\n")
            shutil.copyfile(source, project / source.name)
            shutil.copyfile(ROOT / "tests/rig_2d_fixture.gd", project / "fixture.gd")
            result = subprocess.run(
                [ENGINE, "--headless", "--path", str(project),
                 "--script", "res://fixture.gd", "--quit-after", "90"],
                capture_output=True, timeout=40,
            )
            output = (result.stdout + result.stderr).decode(errors="replace")
            self.assertEqual(result.returncode, 0, output[-1600:])
            self.assertNotIn("ERROR:", output, output[-1600:])
            self.assertIn("RIG_2D_COMPLETE", output, output[-1600:])
