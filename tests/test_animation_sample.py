"""Real imported GLB tracks in a disposable Godot project."""

import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "godot-game-production/scripts/sample_animation.gd"
GODOT = os.environ.get("GODOT_BIN")


def fixture():
    # A non-closing translation, a frozen channel and an independent scale change.
    binary = struct.pack(
        "<30f", 0, 0.5, 1, 0, 0, 0, 2, 0, 0, 1, 0, 0, *([0] * 9), 1, 1, 1, 1, 2, 1, 1, 1, 1
    )
    data = dict(
        asset={"version": "2.0"},
        scene=0,
        scenes=[{"nodes": [0, 1]}],
        nodes=[{"name": "Pivot"}, {"name": "Elsewhere"}],
        buffers=[{"byteLength": len(binary)}],
        bufferViews=[
            dict(buffer=0, byteOffset=o, byteLength=n)
            for o, n in [(0, 12), (12, 36), (48, 36), (84, 36)]
        ],
        accessors=[
            dict(bufferView=i, componentType=5126, count=3, type="VEC3" if i else "SCALAR")
            for i in range(4)
        ],
        animations=[
            dict(
                name=name,
                samplers=[{"input": 0, "output": i}],
                channels=[dict(sampler=0, target={"node": 0, "path": path})],
            )
            for i, (name, path) in enumerate(
                [("Shift_Loop", "translation"), ("Still", "translation"), ("Pulse", "scale")], 1
            )
        ],
    )
    data["accessors"][0].update(min=[0], max=[1])
    body = json.dumps(data).encode()
    body += b" " * (-len(body) % 4)
    return (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(body) + len(binary), len(body), b"JSON")
        + body
        + struct.pack("<I4s", len(binary), b"BIN\0")
        + binary
    )


@unittest.skipUnless(GODOT, "GODOT_BIN")
class Sampler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        p = Path(tmp.name)
        (p / "project.godot").write_text('config_version=5\n[application]\nconfig/name="Tracks"\n')
        (p / "toy.glb").write_bytes(fixture())
        cls.base = [GODOT, "--headless", "--path", str(p)]
        result = subprocess.run([*cls.base, "--import"], capture_output=True, timeout=75)
        if result.returncode or b"ERROR:" in result.stderr:
            raise RuntimeError(result.stderr[-800:])
        # Isolate sampling from Godot 4.7's lossy scale-key reduction.
        config = p / "toy.glb.import"
        options = '_subresources={"nodes":{"PATH:AnimationPlayer":{"optimizer/enabled":false}}}'
        config.write_text(config.read_text().replace("_subresources={}", options))
        result = subprocess.run([*cls.base, "--import"], capture_output=True, timeout=75)
        if result.returncode or b"ERROR:" in result.stderr:
            raise RuntimeError(result.stderr[-800:])

    def sample(self, *args, error=None):
        result = subprocess.run(
            [*self.base, "--script", SCRIPT, "--", "res://toy.glb", *args],
            capture_output=True,
            timeout=20,
        )
        lines = [s for s in result.stdout.splitlines() if s.startswith(b"POSE_SAMPLE ")]
        self.assertNotIn(b"SCRIPT ERROR", result.stderr, result.stderr[-500:])
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error.encode(), result.stderr)
            self.assertFalse(lines)
            return
        self.assertEqual(result.returncode, 0, result.stderr[-500:])
        self.assertEqual(len(lines), 1)
        return json.loads(lines[0].split(b" ", 1)[1])

    def test_direct_motion_and_endpoint(self):
        r = self.sample("Shift", "Pivot", "10")
        self.assertEqual(r["original_loop_mode"], 1)
        self.assertEqual(len(r["samples"]), 11)
        self.assertAlmostEqual(r["duration"], 1, places=5)
        self.assertAlmostEqual(r["position_path"], 3, places=4)
        self.assertAlmostEqual(r["end_gap"], 1, places=4)
        self.assertAlmostEqual(r["samples"][5]["position"][0], 2, places=4)
        self.assertEqual(r["target"], "Pivot")
        self.assertEqual(len(r["glb_sha256"]), 64)
        self.assertAlmostEqual(self.sample("Pulse", "Pivot", "8")["scale_path"], 2, places=4)

    def test_incomplete_or_frozen(self):
        for params, err in [
            (("Ghost", "Pivot", "8"), "clip"),
            (("Pulse", "Lost", "8"), "target"),
            (("Pulse", "Pivot:Fin", "8"), "bone"),
            (("Pulse", "Elsewhere", "8"), "track"),
            (("Still", "Pivot", "8"), "motion"),
            (("Pulse", "../Pivot", "8"), "target"),
            (("Pulse", "Pivot", "4x"), "interval"),
            (("Pulse", "Pivot", "0"), "interval"),
            (("Pulse", "Pivot", "4097"), "interval"),
        ]:
            with self.subTest(params=params):
                self.sample(*params, error=err)
