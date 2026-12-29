"""Protect an approved drawing even when the blink and tracking checks pass."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "godot-game-production/scripts"))


class FacePairs(unittest.TestCase):
    def setUp(self):
        from face_reference_2d import assess
        self.check = assess
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("model", "portrait", "game"):
            (self.root / name).write_bytes(name.encode())
        self.spec = {"smile": dict(source="model", sha256=hashlib.sha256(b"model").hexdigest(),
                                   tick=146, scale=320, cues={"spacing": [80, .025], "iris": [19, .012]})}
        self.draw = dict(tick=146, portrait="portrait", game="game", scale=256,
                         cues={"spacing": 64, "iris": 15}, review="match",
                         note="Soft lifted corner and quiet gray eyes in both views.")
        self.rows = {"smile": self.draw}

    def test_uniform_scale(self):
        self.assertFalse(self.check(self.spec,self.rows,self.root)["issues"])

    def test_reused_capture_pair_is_bound_to_its_tick(self):
        model = dict(self.spec["smile"])
        (self.root / "other").write_bytes(b"another expression sheet")
        model.update(source="other", sha256=hashlib.sha256(b"another expression sheet").hexdigest())
        plan = dict(self.spec, alternate=model)
        rows = dict(self.rows, alternate=dict(self.draw))
        self.assertFalse(self.check(plan, rows, self.root)["issues"])
        model["tick"] = rows["alternate"]["tick"] = 280
        with self.assertRaises(ValueError):
            self.check(plan, rows, self.root)
        rows["alternate"].update(portrait="game", game="portrait")
        with self.assertRaises(ValueError):
            self.check(plan, rows, self.root)

    def test_05e_open_pupils_but_wrong_spacing_and_iris_size(self):
        self.draw["cues"].update(spacing=51, iris=25)
        result = self.check(self.spec,self.rows,self.root)
        self.assertEqual({x["cue"] for x in result["issues"]},{"iris","spacing"})

    def test_reject_even_when_ratios_match(self):
        self.draw["review"]="revise"
        self.assertEqual(self.check(self.spec,self.rows,self.root)["issues"][0]["cue"], "review")

    def test_incomplete_evidence(self):
        for key,val in (("game","unknown"), ("portrait","model"), ("portrait","game"),
                        ("scale",0), ("tick",147), ("note","  "), ("review","pending"),
                        ("cues",{"spacing":64}), ("scale",float("nan"))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(self.spec, {"smile":dict(self.draw,**{key:val})}, self.root)
        with self.assertRaises(ValueError):
            self.check(self.spec, {}, self.root)
        (self.root / "model").write_bytes(b"other")
        with self.assertRaises(ValueError):
            self.check(self.spec, self.rows,self.root)
