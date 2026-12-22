"""Exercise real AnimationTree track filtering and interruption on a disposable rig."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "godot-game-production"


class UpperLayerTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "requires GODOT_BIN")
    def test_graph(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "project.godot").write_text("config_version=5\n")
            shutil.copy(Path(__file__).with_name("upper_fixture.gd"), project / "case.gd")
            driver = ROOT / "scripts/upper_layer.gd"
            if driver.exists():
                shutil.copy(driver, project)
            p = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", temp,
                                "--script", "res://case.gd", "--quit-after", "60"],
                               capture_output=True, timeout=50)
            log = (p.stdout + p.stderr).decode(errors="replace")
            self.assertIn("UNFILTERED_REPRODUCED", log, log)
            self.assertEqual(p.returncode, 0, log)
            self.assertNotIn("ERROR:", log, log)
            self.assertIn("UPPER_CHECKS_OK", log, log)

    def test_routes(self):
        for name in ("SKILL.md", "references/3d/animation.md", "references/godot-3d.md"):
            self.assertIn("blending.md", (ROOT / name).read_text(encoding="utf8"))
        self.assertIn("upper_layer.gd", (ROOT / "references/3d/blending.md").read_text(encoding="utf8"))
