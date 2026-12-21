"""Exercise the packaged modifier on a real skeleton in a fresh Godot process."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ENGINE = os.environ.get("GODOT_BIN")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(ENGINE, "GODOT_BIN")
class RuntimeIK(unittest.TestCase):
    def test_modified_pose_and_failure_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "project.godot").write_text('config_version=5\n[application]\nconfig/name="IK test"\n')
            source = ROOT / "godot-game-production/scripts/runtime_ik.gd"
            self.assertTrue(source.is_file(), "missing reusable runtime IK helper")
            shutil.copyfile(source, p / "runtime_ik.gd")
            shutil.copyfile(ROOT / "tests/ik_fixture.gd", p / "ik_fixture.gd")
            result = subprocess.run(
                [ENGINE, "--headless", "--path", str(p), "--script", "res://ik_fixture.gd", "--quit-after", "64"],
                capture_output=True, timeout=35,
            )
            output = (result.stdout + result.stderr).decode(errors="replace")
            self.assertEqual(result.returncode, 0, output[-1600:])
            self.assertNotIn("ERROR:", output, output[-1600:])
            self.assertIn("IK_FIXTURE_COMPLETE", output, output[-1600:])
