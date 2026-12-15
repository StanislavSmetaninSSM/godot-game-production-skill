import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from PIL import Image
from test_model_artifact import document, glb

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "godot-game-production"
SCRIPT = SKILL / "scripts/delivery_checks.py"


class Delivery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, "-B", SCRIPT, *args], capture_output=True, text=True)
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        return json.loads(p.stdout)

    def test_capture(self):
        path = self.folder / "frame.png"
        Image.new("RGB", (24, 12), "green").save(path)
        ok = self.cli("png", path, "24", "12")
        self.assertEqual(ok["size"], [24, 12])
        self.cli("png", path, "24", "10", code=2)
        valid = path.read_bytes()
        for data in [valid[:24], valid[:-6], valid + b"trailer", valid[:-1] + b"!"]:
            path.write_bytes(data)
            self.cli("png", path, "24", "12", code=2)
        Image.new("RGB", (24, 12)).save(path, format="JPEG")
        self.cli("png", path, "24", "12", code=2)

    def test_incomplete_compressed_still_with_correct_crc(self):
        path = self.folder / "broken.png"
        Image.new("RGB", (24, 12), "green").save(path)
        valid = path.read_bytes()
        offset = valid.index(b"IDAT")
        end = offset + 4 + struct.unpack_from(">I", valid, offset - 4)[0]
        part = valid[offset : end - 1]
        path.write_bytes(
            valid[: offset - 4]
            + struct.pack(">I", len(part) - 4)
            + part
            + struct.pack(">I", zlib.crc32(part))
            + valid[end + 4 :]
        )
        self.cli("png", path, "24", "12", code=2)

    def test_dangling_texture_source(self):
        path = self.folder / "broken.glb"
        data = document()
        data["materials"] = [{"normalTexture": {"index": 0}}]
        for tex, image in [
            ({}, {"uri": "example.png"}),
            ({"source": 0}, {}),
            ({"source": 0}, {"bufferView": 12, "mimeType": "image/png"}),
            ({"extensions": {"EXT_texture_webp": {"source": 1}}}, {"uri": "example.webp"}),
        ]:
            with self.subTest(tex=tex, image=image):
                path.write_bytes(glb(data | {"textures": [tex], "images": [image]}))
                self.cli("glb", self.folder, path.name, code=2)
        data["textures"] = [{"extensions": {"EXT_texture_webp": {"source": 0}}}]
        data["images"] = [{"uri": "example.webp"}]
        path.write_bytes(glb(data))
        self.cli("glb", self.folder, path.name)

    def test_binary_change(self):
        data = document()
        (self.folder / "before.glb").write_bytes(glb(data, bin_bytes=bytes(36)))
        (self.folder / "after.glb").write_bytes(
            glb(data, bin_bytes=struct.pack("<f", 1) + bytes(32))
        )
        result = self.cli("glb", self.folder, "after.glb", "--against", "before.glb", code=1)
        self.assertFalse(result["same_file_bytes"])
        self.assertEqual(result["changed"], [])

    def test_properties_and_binding(self):
        data = document()
        data["materials"] = [{"pbrMetallicRoughness": {"metallicFactor": 0.5}}, {"name": "Tint"}]
        data["meshes"][0]["primitives"][0]["material"] = 0
        data["cameras"] = [{"type": "perspective", "perspective": {"yfov": 1.1, "znear": 0.01}}]
        data["extensions"] = {"KHR_lights_punctual": {"lights": [{"type": "spot", "intensity": 2}]}}
        ref = self.folder / "previous.glb"
        now = self.folder / "now.glb"
        ref.write_bytes(glb(data))
        now.write_bytes(ref.read_bytes())
        args = ("glb", self.folder, "now.glb", "--against", "previous.glb")
        self.assertEqual(self.cli(*args)["changed"], [])
        data["materials"][0]["pbrMetallicRoughness"]["metallicFactor"] = 0.3
        data["meshes"][0]["primitives"][0]["material"] = 1
        data["cameras"][0]["perspective"]["yfov"] = 1.2
        data["extensions"]["KHR_lights_punctual"]["lights"][0]["intensity"] = 3
        now.write_bytes(glb(data))
        r = self.cli(*args, code=1)
        self.assertTrue({"materials", "bindings", "cameras", "lights"} <= set(r["changed"]))
        for part in [
            {"materials": [{"normalTexture": {"index": 0}}]},
            {"cameras": [{"type": "perspective", "perspective": {"yfov": -1, "znear": 1}}]},
            {"nodes": [{"camera": 7}]},
            {"extensions": {"KHR_lights_punctual": {"lights": [{"type": "point", "range": 0}]}}},
        ]:
            now.write_bytes(glb(data | part))
            self.cli("glb", self.folder, "now.glb", code=2)

    def test_package_routes(self):
        root = (SKILL / "SKILL.md").read_text(encoding="utf8")
        self.assertIn("references/godot-checks.md", root)
        for file, words in {
            "godot-checks.md": ["godot_probe.py", "physics", "UID", "tap"],
            "3d/vehicles.md": ["pitch", "slip", "bus"],
            "quality-tools.md": ["delivery_checks.py", "png", "glb"],
            "3d/production.md": ["vehicles.md"],
        }.items():
            text = (SKILL / "references" / file).read_text(encoding="utf8")
            for word in words:
                self.assertIn(word, text)
