"""Local authoring and diagnostic contracts. No external accounts or services."""

import copy
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "godot-game-production"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


class Routing(unittest.TestCase):
    def test_local_before_resolver(self):
        for route in [
            "SKILL.md",
            "references/production-assets.md",
            "references/model-generation.md",
            "references/godot-3d.md",
            "references/runtimes/codex.md",
            "references/runtimes/kimi.md",
        ]:
            with self.subTest(route=route):
                doc = (SKILL / route).read_text(encoding="utf8")
                self.assertIn("3d/production.md", doc)
                self.assertIn("without model-provider resolution", doc)
                self.assertNotIn("Before any 3D model generation or processing", doc)
                if "scripts/model_provider.py resolve" in doc:
                    self.assertLess(
                        doc.index("3d/production.md"),
                        doc.index("scripts/model_provider.py resolve"),
                    )
        self.assertNotIn(
            "3d/production.md", (SKILL / "references/godot-2d.md").read_text(encoding="utf8")
        )

    def test_guide_links(self):
        folder = SKILL / "references" / "3d"
        main = (folder / "production.md").read_text(encoding="utf8")
        for page in [
            "design",
            "forms",
            "characters",
            "creatures",
            "world",
            "objects",
            "surfaces",
            "recovery",
            "motion",
            "delivery",
            "tools",
        ]:
            self.assertIn("(" + page + ".md)", main)
        for doc in folder.glob("*.md"):
            for target in re.findall(r"\]\(([^)#:]+)\)", doc.read_text(encoding="utf8")):
                self.assertTrue((doc.parent / target).is_file(), (doc, target))


class Geometry(unittest.TestCase):
    def test_profiles(self):
        from form_sections import sections

        line = [(0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 0, 4), (0, 0, 8)]
        vertices, faces, maps = sections(line, [(2, 1)] * 5, sides=8, axis=(1, 0, 0))
        self.assertEqual((len(vertices), len(faces)), (40, 34))
        np.testing.assert_allclose(vertices[0], [2, 0, 0])
        np.testing.assert_allclose(vertices[2], [0, 1, 0], atol=1e-6)
        self.assertAlmostEqual(maps[0][-1][1], 0.125)
        self.assertEqual([len(row) for row in maps], [len(face) for face in faces])
        edges = [(a, b) for face in faces for a, b in zip(face, face[1:] + face[:1])]
        self.assertCountEqual(edges, [(b, a) for a, b in edges])
        self.assertEqual(len(set(edges)), len(edges))

    def test_curves_and_invalid_sections(self):
        from form_sections import sections

        path = [(0, 0, 0), (0, 0, 1), (0.1, 0, 2), (0, 0, 3)]
        vs, _, _ = sections(path, [(0.1, 0.2)] * 4, sides=8)
        for i in (1, 2, 3):
            a, b = (np.array(vs[j * 8]) - path[j] for j in (i - 1, i))
            self.assertGreater(np.dot(a, b), 0)
        for p, r in [
            (path, [(1, 1)]),
            (path, [(1, 0)] * 4),
            (path, [(1, math.nan)] * 4),
            ([path[0]] * 2, [(1, 2)] * 2),
            (path[:2] + path[:1], [(1, 2)] * 3),
        ]:
            with self.assertRaises(ValueError):
                sections(p, r)


class Diagnostic(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.mask = np.zeros((20, 24), dtype=bool)
        self.mask[4:14, 5:15] = 1

    def run_cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "compare_3d.py"), *args],
            capture_output=True,
            text=True,
            cwd=self.home,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        if not success:
            self.assertNotIn("Traceback", result.stderr)

    def test_distance_and_overlap(self):
        from compare_3d import mask_metrics

        self.assertEqual(mask_metrics(self.mask, self.mask)["iou"], 1)
        shifted = np.roll(self.mask, 2, axis=1)
        metrics = mask_metrics(self.mask, shifted)
        self.assertAlmostEqual(metrics["iou"], 2 / 3)
        self.assertEqual(metrics["p95_px"], 2)
        self.assertEqual(metrics["changed_pixels"], 40)
        for other in [self.mask[:10], self.mask * False, np.ones_like(self.mask)]:
            with self.assertRaises(ValueError):
                mask_metrics(self.mask, other)

    def test_visibility_and_preservation(self):
        for name in ["ref", "new"]:
            Image.fromarray(self.mask.astype("uint8") * 255).save(self.home / (name + ".png"))
        pts = self.home / "points.json"
        pts.write_text(
            json.dumps(
                [
                    dict(name="ear", a=[5, 5], b=[8, 9], visibility="visible"),
                    dict(name="eye", visibility="hidden"),
                ]
            )
        )
        args = ("masks", "ref.png", "new.png", "out", "--points", "points.json")
        self.run_cli(*args)
        result = self.home / "out/report.json"
        data = result.read_bytes()
        obj = json.loads(data)
        self.assertEqual(obj["status"], "UNREGISTERED")
        self.assertEqual(obj["landmarks"]["ear"]["distance_px"], 5)
        self.assertIsNone(obj["landmarks"]["eye"]["distance_px"])
        self.assertTrue((self.home / "out/overlay.png").is_file())
        self.run_cli(*args, success=False)
        self.assertEqual(data, result.read_bytes())
        pts.write_text('[{"name":"bad","a":[999,0],"b":[1,1],"visibility":"visible"}]')
        self.run_cli(*args[:3], "invalid", "--points", "points.json", success=False)

    def test_unusable_masks_and_camera_mismatch(self):
        for name in ["ref", "new"]:
            Image.fromarray(self.mask.astype("uint8") * 255).save(self.home / (name + ".png"))
        Image.new("RGB", (24, 20), "green").save(self.home / "color.png")
        self.run_cli("masks", "ref.png", "color.png", "bad", success=False)
        for folder, frame in [("a", 1), ("b", 2)]:
            d = self.home / folder
            d.mkdir()
            (d / "front.png").write_bytes((self.home / "ref.png").read_bytes())
            (d / "audit.json").write_text(
                json.dumps(
                    {
                        "camera": {"span": 3},
                        "frame": frame,
                        "views": {
                            "front.png": hashlib.sha256((d / "front.png").read_bytes()).hexdigest()
                        },
                    }
                )
            )
        self.run_cli(
            "masks", "a/front.png", "b/front.png", "bad-camera", "--aligned", success=False
        )

    def test_unsynchronized_audits(self):
        for label, start in [("a", 0), ("b", 1 / 24)]:
            d = self.home / label
            d.mkdir()
            f = d / "front.png"
            Image.fromarray(self.mask.astype("uint8") * 255).save(f)
            (d / "audit.json").write_text(
                json.dumps(
                    dict(
                        camera={"span": 3},
                        frame=12,
                        fps=24,
                        clip_start_seconds={"Wave": start},
                        views={"front.png": hashlib.sha256(f.read_bytes()).hexdigest()},
                    )
                )
            )
        self.run_cli(
            "masks", "a/front.png", "b/front.png", "false_sync", "--aligned", success=False
        )

    def test_time_bindings_and_surface_slots(self):
        from compare_3d import delivery_delta

        obj = dict(
            parent=None,
            type="MESH",
            materials=["Ink"],
            bones={},
            armature=None,
            bounds=[[0, 0, 0], [1, 1, 1]],
            pivot=[0, 0, 0],
            uv=["Base"],
            shapes=[],
        )
        src = dict(
            schema="local-model/v1",
            frame=1,
            objects={"Fox": obj},
            clips={"Run": 1},
            fps=24,
            clip_start_seconds={"Run": 1 / 24},
        )
        for invalid in (
            dict(clip_start_seconds={"Run": math.nan}),
            dict(clip_start_seconds={"Run": True}),
            dict(unit_scale=True),
            dict(fps=0),
            dict(fps=math.inf),
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                delivery_delta(src, dict(src, **invalid), 0.001)
        for delta in (
            dict(clip_start_seconds={"Run": 0}),
            dict(fps=30),
            dict(objects={"Fox": dict(obj, uv=[])}),
            dict(objects={"Fox": dict(obj, pivot=[1, 0, 0])}),
        ):
            self.assertTrue(delivery_delta(src, dict(src, **delta), 0.001), delta)

    def test_structural_regressions(self):
        from compare_3d import delivery_delta

        src = {
            "schema": "local-model/v1",
            "frame": 1,
            "objects": {
                "Hat": {
                    "parent": None,
                    "type": "MESH",
                    "materials": ["Felt"],
                    "bones": {},
                    "bounds": [[0, 0, 0], [1, 1, 1]],
                    "armature": None,
                }
            },
            "clips": {"Wave": 1.0},
        }
        self.assertFalse(delivery_delta(src, src, 0.001))
        for key, value in [
            ("materials", []),
            ("parent", "Wrong"),
            ("bounds", [[0, 0, 0], [1, 2, 1]]),
            ("armature", "invalid"),
        ]:
            dst = copy.deepcopy(src)
            dst["objects"]["Hat"][key] = value
            self.assertTrue(delivery_delta(src, dst, 0.001), key)
        for key in ["objects", "clips"]:
            dst = dict(src, **{key: {}})
            self.assertTrue(delivery_delta(src, dst, 0.001))
        for name, report in [("source", src), ("target", dict(src, clips={}))]:
            (self.home / name).write_text(json.dumps(report))
        self.run_cli("delivery", "source", "target", "mismatch", success=False)
        self.assertIn("Wave", (self.home / "mismatch/report.json").read_text())
        self.run_cli("delivery", "source", "target", "unsafe", "--tolerance", "nan", success=False)
        self.run_cli("delivery", "source", "source", "same", success=False)
