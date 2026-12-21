"""Exercise the packaged baker and strict 60 Hz cycle check in a real viewport."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ENGINE = os.environ.get("GODOT_BIN")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(ENGINE and os.environ.get("LOCAL_2D_DISPLAY") == "1",
                     "requires GODOT_BIN and LOCAL_2D_DISPLAY=1")
class Smooth2D(unittest.TestCase):
    def test_animated_sprite_cadence(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "project.godot").write_text(
                'config_version=5\n[application]\nconfig/name="Motion test"\n'
            )
            source = ROOT / "godot-game-production/scripts/motion_2d.gd"
            self.assertTrue(source.is_file(), "missing 2D motion sampler")
            shutil.copyfile(source, project / "motion_2d.gd")
            shutil.copyfile(ROOT / "tests/smooth_fixture.gd", project / "fixture.gd")
            result = subprocess.run(
                [ENGINE, "--path", str(project), "--resolution", "128x64",
                 "--position", "2100,1600", "--script", "res://fixture.gd",
                 "--quit-after", "520"],
                capture_output=True, timeout=65,
            )
            output = (result.stdout + result.stderr).decode(errors="replace")
            self.assertEqual(result.returncode, 0, output[-1600:])
            self.assertNotIn("ERROR:", output, output[-1600:])
            self.assertIn("SMOOTH_FIXTURE_COMPLETE", output, output[-1600:])
