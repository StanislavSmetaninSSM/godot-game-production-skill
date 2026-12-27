"""1.3.0 local workflow contracts. Engine cases always use disposable projects."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from PIL import Image

S = Path(__file__).resolve().parents[1] / "godot-game-production/scripts"
BLENDER = os.environ.get("BLENDER_BIN")
GODOT = os.environ.get("GODOT_BIN")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class Local(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)

    def cli(self, *args, tool="workflow_3d.py", ok=True):
        p = subprocess.run(
            [sys.executable, "-B", S / tool, *args], capture_output=True, timeout=100
        )
        self.assertEqual(p.returncode == 0, ok, (p.stdout + p.stderr)[-500:])
        if ok:
            return json.loads(p.stdout)

    def test_preview_and_remembered_docs(self):
        args = ["build", "--subjects", "robot", "prop", "plant", "--reference"]
        trace = self.root / "log"
        preview = self.cli("preview", *args, "--trace", trace)
        self.assertEqual(preview["phases"], ["design", "model"])
        self.assertNotIn("body", json.dumps(preview))
        self.assertIn("world.md", json.dumps(preview))
        self.assertEqual(self.cli("preview", "export")["phases"], ["export"])
        self.assertEqual(self.cli("preview", "review")["phases"], ["review"])
        self.assertEqual(self.cli("preview", *args, "--export")["phases"][-1], "export")
        self.cli("read", *args, "--phase", "export", ok=False)
        self.cli("preview", "review", "--export", ok=False)
        first = self.cli("read", *args, "--phase", "design", "--budget", "1")
        self.assertTrue(first["missing"])
        self.assertFalse(first["receipts"])
        saved = self.root / "saved.json"
        saved.write_text(json.dumps(first))
        self.cli("read", *args, "--phase", "model", "--retained", saved, ok=False)
        page = self.cli("read", *args, "--phase", "design")
        self.assertTrue(page["delivered"])
        saved = self.root / "saved.json"
        saved.write_text(json.dumps(page))
        again = self.cli("read", *args, "--phase", "design", "--retained", saved)
        self.assertFalse(again["delivered"])
        self.assertEqual(again["receipts"], page["receipts"])
        self.cli("read", *args, "--export", "--phase", "design", "--retained", saved, ok=False)
        page["receipts"][next(iter(page["receipts"]))] = "0" * 64
        saved.write_text(json.dumps(page))
        self.assertTrue(
            self.cli("read", *args, "--phase", "design", "--retained", saved)["delivered"]
        )
        self.cli("read", *args, "--phase", "model", "--retained", saved, ok=False)
        event = json.loads(trace.read_text())
        self.assertEqual(event["kind"], "context")
        self.assertEqual(event["action"], "build")

    def test_handoff(self):
        src = self.root / "private_model.glb"
        src.write_bytes(b"not logged")
        target = self.root / "new.glb"
        trace = self.root / "trace.jsonl"
        self.cli("copy", src, target, "--sha256", "0" * 64, "--trace", trace, ok=False)
        self.assertFalse(target.exists())
        result = self.cli("copy", src, target, "--sha256", sha(src), "--trace", trace)
        self.assertEqual(result["sha256"], sha(target))
        self.cli("copy", src, target, ok=False)
        self.assertEqual(target.read_bytes(), src.read_bytes())
        self.cli("record", "review", target, "--trace", trace)
        self.assertNotIn("private_model", trace.read_text())
        self.assertNotIn("not logged", trace.read_text())
        rows = list(map(json.loads, trace.read_text().splitlines()))
        self.assertEqual([x["kind"] for x in rows], ["transfer", "transfer", "attestation"])
        self.assertEqual(rows[0]["status"], "error")
        src.write_bytes(bytes(1048577))
        self.cli("copy", src, self.root / "too-big", "--limit-mib", "1", ok=False)
        self.assertFalse((self.root / "too-big").exists())

    def test_material_measurement(self):
        def fixture(tag, rgba):
            art = self.root / (tag + ".glb")
            art.write_bytes(tag.encode())
            out = self.root / tag
            out.mkdir()
            im = Image.new("RGBA", (64, 64))
            im.putpixel((31, 31), rgba)
            im.save(out / "front.png")
            data = dict(
                schema="local-model/v1",
                sha256=sha(art),
                file=art.name,
                frame=1,
                blender="4.5",
                unit_scale=1,
                fps=24,
                camera=dict(
                    recipe="material-v1", span=4, center=[0, 0, 0], size=64, script_sha256="a" * 64
                ),
                objects={"Case": {"type": "MESH"}},
                subjects=["Case"],
                views={"front.png": sha(out / "front.png")},
            )
            (out / "audit.json").write_text(json.dumps(data))
            return art, out

        a, b = fixture("a", (255, 0, 0, 255)), fixture("b", (255, 0, 0, 120))

        def inspect(name, ok):
            return self.cli(
                *a, *b, self.root / name, "--view", "front", tool="material_delta.py", ok=ok
            )

        r = inspect("valid", True)
        self.assertEqual(r["foreground_pixels"], 1)
        self.assertGreater(r["peak"], 0.5)
        path = b[1] / "audit.json"
        data = json.loads(path.read_text())
        for field, value in [
            ("subjects", ["Other"]),
            ("frame", 2),
            ("objects", {}),
            ("camera", data["camera"] | dict(span=3)),
            ("views", {"front.png": "0" * 64}),
        ]:
            path.write_text(json.dumps(data | {field: value}))
            inspect(field, False)
        path.write_text(json.dumps(data))
        self.cli(*a, *a, self.root / "self", "--view", "front", tool="material_delta.py", ok=False)
        b[0].write_bytes(b"new")
        inspect("stale", False)

    def test_mask_selection(self):
        paths = []
        for i, subject in enumerate(["Body", "Head"]):
            directory = self.root / str(i)
            directory.mkdir()
            snap = directory / "front.png"
            image = Image.new("RGBA", (64, 64))
            image.putpixel((22, 24), (50, 25, 25, 255))
            image.save(snap)
            audit = dict(
                camera={"size": 64}, subjects=[subject], frame=1, views={snap.name: sha(snap)}
            )
            (directory / "audit.json").write_text(json.dumps(audit))
            paths.append(snap)
        self.cli("masks", *paths, self.root / "compare", tool="compare_3d.py", ok=False)

    @unittest.skipUnless(GODOT, "GODOT_BIN")
    def test_real_import(self):
        p = self.root / "game"
        p.mkdir()
        (p / "project.godot").write_text(
            'config_version=5\n[application]\nconfig/name="Import check"\n'
        )
        (p / "app.gd").write_text("extends Node\n")
        out = self.root / "proof"
        cmd = [
            sys.executable,
            S / "godot_probe.py",
            "resources",
            p,
            out,
            "--godot",
            GODOT,
            "--import-timeout",
            "70",
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=95)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads((out / "report.json").read_text())
        self.assertEqual([r["stage"] for r in report["phases"]], ["import", "resources"])
        self.assertEqual(sha(out / "import.log"), report["phases"][0]["sha256"])

    def test_import_timeout_and_marker(self):
        sys.path.insert(0, str(S))
        self.addCleanup(sys.path.pop, 0)
        import godot_probe as gp

        for i, program in enumerate(
            [
                "import os,time;os.write(1,b'partial\\xff');time.sleep(8)",
                "print('Godot Engine v4')",
                "print('[ DONE ] first_scan_filesystem\\n[ DONE ] loading_editor_layout\\nERROR: broken')",
                "import time;time.sleep(8)",
            ]
        ):
            log = self.root / f"{i}.log"
            record = {}
            with self.assertRaises((ValueError, subprocess.TimeoutExpired)):
                gp.import_project([sys.executable, "-c", program], log, record, 1)
            self.assertEqual(sha(log), record["sha256"])
            if i == 0:
                self.assertIn(b"partial\xff", log.read_bytes())

    @unittest.skipUnless(BLENDER, "BLENDER_BIN")
    def test_scene_overrides_and_linked_names(self):
        check = self.root / "verify.py"
        check.write_text("""import bpy, runpy, sys
from pathlib import Path
from types import SimpleNamespace
audit = runpy.run_path(sys.argv[-1])
scene = bpy.context.scene
root = Path(__file__).parent
settings = SimpleNamespace(only=["Cube"], expect_object=[], expect_collection=[],
    expect_material=[], size=64, span=5, center=[0, 0, 0], views=["front"], appearance=True)
issues = []
def reject(case):
    try:
        audit['require_names'](scene, settings)
    except ValueError:
        return
    issues.append(case)

parent = bpy.data.collections.new("Parent")
scene.collection.children.link(parent)
child = bpy.data.collections.new("Child")
parent.children.link(child)
mesh = scene.objects['Cube'].copy()
child.objects.link(mesh)
bpy.context.view_layer.update()
parent.hide_render = True
settings.only.append(mesh.name)
reject("render-hidden parent")
settings.only.pop()
parent.hide_render = False
audit['require_names'](scene, settings)
audit['capture'](scene, settings, root)
(root / "front.png").rename(root / "first.png")
scene.render.image_settings.color_management = 'OVERRIDE'
scene.render.image_settings.view_settings.exposure = 2
scene.display_settings.display_device = 'Display P3'
scene.cycles.sample_clamp_direct = 0.02
scene.cycles.film_transparent_glass = True
audit['capture'](scene, settings, root)
if scene.render.image_settings.color_management != 'FOLLOW_SCENE':
    issues.append("unstable recipe")
library = str(root / 'lib.blend')
bpy.data.libraries.write(library, {scene.objects['Cube']})
with bpy.data.libraries.load(library, link=True) as (_, incoming):
    incoming.objects = ['Cube']
scene.collection.objects.link(incoming.objects[0])
bpy.context.view_layer.update()
assert len([o for o in scene.objects if o.name == "Cube"]) == 2
reject("ambiguous linked name")
assert not issues, issues
""")
        proc = subprocess.run(
            [
                BLENDER,
                "-b",
                "--factory-startup",
                "--disable-autoexec",
                "--python-exit-code",
                "1",
                "--python",
                check,
                "--",
                S / "blender_audit.py",
            ],
            capture_output=True,
            timeout=100,
        )
        self.assertEqual(proc.returncode, 0, (proc.stdout + proc.stderr)[-800:])
        with Image.open(self.root / "first.png") as first, Image.open(
            self.root / "front.png"
        ) as second:
            self.assertEqual(first.mode, "RGBA")
            self.assertIsNotNone(first.getbbox())
            self.assertEqual(first.tobytes(), second.tobytes())

    @unittest.skipUnless(BLENDER, "BLENDER_BIN")
    def test_saved_isolation(self):
        sample = self.root / "trial.blend"
        expr = (
            "import bpy;bpy.data.objects['Camera'].hide_render=True;bpy.ops.wm.save_as_mainfile(filepath="
            + repr(str(sample))
            + ")"
        )
        pre = [BLENDER, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1"]
        subprocess.run([*pre, "--python-expr", expr], check=True, timeout=100, capture_output=True)
        before = sha(sample)
        for i, option in enumerate(
            [
                ["--expect-material", "Nonexistent"],
                ["--only", "Camera"],
                ["--only", "missing"],
                ["--only", "Cube", "--only", "Cube"],
                ["--only", "Cube", "--expect-object", "Cube", "--expect-collection", "Collection"],
            ]
        ):
            out = self.root / str(i)
            r = subprocess.run(
                [
                    *pre,
                    "--python",
                    S / "blender_audit.py",
                    "--",
                    sample,
                    out,
                    "--appearance",
                    "--center",
                    "0",
                    "0",
                    "0",
                    "--span",
                    "5",
                    "--size",
                    "64",
                    "--views",
                    "front",
                    *option,
                ],
                capture_output=True,
                timeout=100,
            )
            self.assertEqual(r.returncode == 0, i == 4, (r.stderr + r.stdout)[-500:])
            if i == 4:
                self.assertEqual(json.loads((out / "audit.json").read_text())["subjects"], ["Cube"])
        self.assertEqual(before, sha(sample))
