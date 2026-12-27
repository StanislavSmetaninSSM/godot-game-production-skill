"""Run garment contacts in an isolated Godot project."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "godot-game-production"


class ContactTests(unittest.TestCase):
    def test_routing(self):
        for path in ["SKILL.md", "references/secondary-motion.md", "references/motion-quality.md",
                     "references/2d-smooth-motion.md", "references/3d/animation.md"]:
            self.assertIn("character-contacts.md", (SKILL / path).read_text(encoding="utf8"), path)
        self.assertIn("character_contact.gd", (SKILL / "references/character-contacts.md").read_text(encoding="utf8"))

    def test_exterior_and_tempo_guidance(self):
        contact = (SKILL / "references/character-contacts.md").read_text(encoding="utf8")
        self.assertIn("outward_travel", contact)
        self.assertIn("containment", contact)
        motion = (SKILL / "references/motion-quality.md").read_text(encoding="utf8")
        self.assertIn("stride frequency", motion)

    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "needs Godot")
    def test_surfaces_and_cover(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "project.godot").write_text("config_version=5\n")
            shutil.copy(HERE / "contact_fixture.gd", root)
            helper = SKILL / "scripts/character_contact.gd"
            if helper.is_file():
                shutil.copy(helper, root)
            p = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", tmp,
                                "--script", "res://contact_fixture.gd", "--quit-after", "4"],
                               capture_output=True, timeout=30)
            out = (p.stdout+p.stderr).decode(errors="replace")
            self.assertIn("CONTACT_OK", out, out)
            self.assertNotIn("ERROR:", out, out)
            self.assertEqual(p.returncode, 0, out)
