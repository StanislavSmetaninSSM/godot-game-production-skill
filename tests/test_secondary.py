"""Exercise secondary motion in a fresh project with a real Godot runtime."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "godot-game-production"


class SecondaryTests(unittest.TestCase):
    def test_routing(self):
        for name in ("SKILL.md", "references/motion-quality.md",
                     "references/3d/animation.md", "references/2d-smooth-motion.md"):
            self.assertTrue("secondary-motion.md" in (SKILL/name).read_text(encoding="utf8"), name)
        self.assertIn("secondary_chain.gd", (SKILL/"references/secondary-motion.md").read_text(encoding="utf8"))

    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "needs Godot")
    def test_response(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/"project.godot").write_text("config_version=5\n")
            shutil.copy(HERE/"secondary_fixture.gd", root)
            solver = SKILL/"scripts/secondary_chain.gd"
            if solver.exists():
                shutil.copy(solver, root)
            result = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", directory,
                                     "--script", "res://secondary_fixture.gd", "--quit-after", "5"],
                                    capture_output=True, timeout=35)
            output = (result.stdout+result.stderr).decode(errors="replace")
            self.assertIn("RIGID_RESIDUAL 0", output, output)
            self.assertNotIn("ERROR:", output, output)
            self.assertEqual(result.returncode, 0, output)
            self.assertIn("SECONDARY_OK", output, output)
