"""Opt-in offline round trip. Set BLENDER_BIN and GODOT_BIN to engine executables."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests/fixtures/local_3d"


@unittest.skipUnless(
    os.environ.get("BLENDER_BIN") and os.environ.get("GODOT_BIN"),
    "Set BLENDER_BIN and GODOT_BIN to test local engines",
)
class LocalEngines(unittest.TestCase):
    def test_delivery(self):
        if os.environ.get("LOCAL_3D_OUT"):
            home = Path(os.environ["LOCAL_3D_OUT"]).resolve()
            home.mkdir(parents=True, exist_ok=False)
        else:
            temp = tempfile.TemporaryDirectory()
            self.addCleanup(temp.cleanup)
            home = Path(temp.name)
        scripts = home / "installed skill/scripts"
        shutil.copytree(ROOT / "godot-game-production/scripts", scripts)
        game = home / "game"
        game.mkdir()

        def invoke(name, *args):
            result = subprocess.run(
                args, cwd=home, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180
            )
            (home / (name + ".log")).write_bytes(result.stdout)
            log = result.stdout.decode("utf8", "replace")
            self.assertEqual(result.returncode, 0, log[-1900:])
            return log

        blender = [
            os.environ["BLENDER_BIN"],
            "--background",
            "--factory-startup",
            "--disable-autoexec",
            "--python-exit-code",
            "1",
            "--python",
        ]
        godot = [os.environ["GODOT_BIN"], "--path", game, "--audio-driver", "Dummy"]
        self.assertIn(
            "CONTACT_SURFACES_OK",
            invoke("contacts", *blender, FIX / "contact_probe.py", "--", scripts),
        )
        invoke("build", *blender, FIX / "make_scene.py", "--", scripts, home)
        model = game / "courier.glb"
        src = home / "courier.blend"
        check = json.loads(
            invoke(
                "inspect",
                sys.executable,
                scripts / "model_artifact.py",
                "inspect",
                "--project-root",
                game,
                "--model",
                model.name,
            )
        )
        self.assertEqual(check["triangle_count_status"], "verified")
        self.assertGreater(check["triangle_count"], 0)
        tool = scripts / "compare_3d.py"
        for key, path in [("original", src), ("imported", model)]:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            invoke(
                key,
                *blender,
                scripts / "blender_audit.py",
                "--",
                path,
                home / key,
                "--center",
                "0",
                "0",
                "1.50",
                "--span",
                "5.0",
                "--size",
                "384",
                "--views",
                "front",
                "quarter",
                "--frame",
                "12",
                "--pair",
                "Nose",
                "Muzzle"
            )
            self.assertEqual(digest, hashlib.sha256(path.read_bytes()).hexdigest())
            obs = json.loads((home / key / "audit.json").read_bytes())
            self.assertEqual(obs["sha256"], digest)
            self.assertTrue(obs["clips"])
            self.assertEqual(obs["objects"]["Tail"]["used_slots"], [0, 1])
            self.assertEqual(obs["contacts"][0]["pair"], ["Nose", "Muzzle"])
            self.assertGreater(obs["contacts"][0]["triangle_intersections"], 0)
            self.assertIn("Tail", obs["objects"])
            self.assertTrue((home / key / "quarter.png").exists())
        invoke(
            "compare",
            sys.executable,
            tool,
            "delivery",
            "original/audit.json",
            "imported/audit.json",
            "difference",
            "--tolerance",
            "0.005",
        )
        invoke(
            "masks",
            sys.executable,
            tool,
            "masks",
            "original/front.png",
            "imported/front.png",
            "outline",
            "--aligned",
        )
        metric = json.loads((home / "outline/report.json").read_bytes())
        self.assertGreater(metric["iou"], 0.97)  # same synthetic fixture, same camera only
        for file in ["project.godot", "check.gd", "check.tscn"]:
            shutil.copy2(FIX / file, game / file)
        if "mono" in Path(godot[0]).name.lower():
            runtime = shutil.which("dotnet")
            self.assertTrue(runtime, "Godot Mono needs dotnet on the test process PATH")
            self.assertTrue(invoke("sdks", runtime, "--list-sdks").strip(), "No SDK found")
        imported = invoke("godot-import", *godot, "--headless", "--import")
        self.assertNotIn("ERROR:", imported)
        display = os.environ.get("LOCAL_3D_DISPLAY") == "1"
        run = ["--rendering-method", "gl_compatibility"] if display else ["--headless"]
        log = invoke(
            "play", *godot, *run, "--quit-after", "240", "--", "capture" if display else "headless"
        )
        self.assertIn("LOCAL_3D_PLAYBACK_OK", log)
        self.assertNotIn("ERROR:", log)
        if display:
            self.assertTrue((home / "godot.png").is_file())
