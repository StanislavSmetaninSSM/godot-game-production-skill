"""Exercise pose transfer on actual Skeleton3D resources in Godot."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "godot-game-production"


class TransferTests(unittest.TestCase):
    def test_discovery(self):
        for f in ("SKILL.md", "references/godot-3d.md", "references/3d/animation.md"):
            self.assertIn("retarget.md", (SKILL / f).read_text(encoding="utf8"))
        self.assertIn("retarget.gd", (SKILL / "references/3d/retarget.md").read_text(encoding="utf8"))

    @unittest.skipUnless(os.getenv("GODOT_BIN"), "requires Godot")
    def test_pose(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            (path / "project.godot").write_text("config_version=5\n")
            shutil.copy(Path(__file__).with_name("retarget_fixture.gd"), path)
            driver = SKILL / "scripts/retarget.gd"
            if driver.exists():
                shutil.copy(driver, path)
            p = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", d,
                                "--script", "res://retarget_fixture.gd", "--quit-after", "50"],
                               capture_output=True, timeout=45)
            log = (p.stdout + p.stderr).decode(errors="replace")
            self.assertIn("NAIVE_WRONG", log, log)
            self.assertEqual(p.returncode, 0, log)
            self.assertNotIn("ERROR:", log, log)
            self.assertIn("SOCKET_OK", log, log)
            self.assertIn("TRANSFER_OK", log, log)
