"""Rendered character detail checks. No gameplay or quality verdict from pixels."""
import copy
import importlib.util
from pathlib import Path
import unittest

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "godot-game-production/scripts/art_check.py"


class ArtChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("art_check", SOURCE)
        cls.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)

    def test_route(self):
        root = SOURCE.parents[1]
        for path in ["SKILL.md", "references/visual-quality.md",
                     "references/production-assets.md", "references/motion-quality.md"]:
            self.assertIn("character-art.md", (root/path).read_text(encoding="utf8"))
        self.assertIn("art_check.py", (root/"references/character-art.md").read_text(encoding="utf8"))

    @unittest.skipUnless(Image, "pixel fixtures require Pillow")
    def test_pixels(self):
        def make(k, hide=False):
            im = Image.new("RGB", (36, 18), (255, 245, 170))
            im.putpixel((0, 0), (k, 50, 100))
            if not hide:
                im.paste((13, 21, 47), (6, 6, 11, 12))
            im.paste((10, 20, 50), (24, 6, 29, 12))
            return im

        def feature(x):
            return dict(box=[x, 3, 12, 12], color=[10, 20, 50], tolerance=3,
                        pixels=[28, 32], span=[5, 6])

        plan = [dict(near=feature(20), far=feature(2)) for _ in range(3)]
        plan[1]["far"].update(pixels=[0, 0], span=[0, 0])
        frames = [(k, make(k, k==1)) for k in range(3)]

        def audit(stream=frames, rules=plan, **kwargs):
            return self.tool.audit(iter(stream), rules, (36, 18), **kwargs)

        self.assertEqual(audit()["ticks"], 3)
        bad = make(2, True)
        bad.paste((10, 20, 50), (3, 4, 6, 14))  # same area, collapsed width
        for label, stream in [
            ("gone", frames[:2]+[(2, make(2, True))]),
            ("thin", frames[:2]+[(2, bad)]),
            ("wrong blink", [frames[0], (1, make(1)), frames[2]]),
            ("out of order", frames[::-1]), ("short", frames[:2]),
            ("extra", frames+[frames[2]]), ("bool", [(False, make(0))]+frames[1:]),
            ("reused", frames[:2]+[(2, make(0))]),
            ("alpha", [(0, make(0).convert("RGBA"))]+frames[1:]),
            ("size", [(0, Image.new("RGB", (37,18)))]+frames[1:])
        ]:
            with self.subTest(label=label), self.assertRaises(ValueError):
                audit(stream)
        self.assertEqual(audit(frames[:2]+[(2, make(0))], unique=False)["ticks"],3)
        for key, value in [("box", [-1,0,6,8]), ("box",[28,0,9,6]), ("box",[20,3,12,12]),
                           ("tolerance",255), ("tolerance",True), ("pixels",[0,144]),
                           ("span",[1,13]), ("color",[0,0,256]), ("extra", 1)]:
            rules = copy.deepcopy(plan)
            rules[0]["far"][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                audit(rules=rules)
        with self.assertRaises(ValueError):
            audit(rules=[])
        del plan[-1]["near"]
        with self.assertRaises(ValueError):
            audit()
