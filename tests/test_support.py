"""Integration tests for the moving foot route in a clean Godot project."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "godot-game-production"


class SupportTests(unittest.TestCase):
    def test_route(self):
        for path in ("SKILL.md", "references/3d/runtime-ik.md"):
            self.assertIn("foot_support.gd", (SKILL / path).read_text(encoding="utf8"))

    @unittest.skipUnless(os.getenv("GODOT_BIN"), "requires Godot")
    def test_contact(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "project.godot").write_text("config_version=5\n")
            shutil.copy(HERE / "support_fixture.gd", project)
            for name in ("runtime_ik.gd", "foot_support.gd"):
                src = SKILL / "scripts" / name
                if src.exists():
                    shutil.copy(src, project)
            result = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", tmp,
                                     "--script", "res://support_fixture.gd", "--quit-after", "60"],
                                    capture_output=True, timeout=35)
            log = (result.stdout + result.stderr).decode(errors="replace")
            self.assertIn("NODE_ALONE_STILL_LOCKED", log, log)
            self.assertNotIn("ERROR:", log, log)
            self.assertEqual(result.returncode, 0, log)
            self.assertIn("SUPPORT_OK", log, log)
