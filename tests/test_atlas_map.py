"""A real Blender round trip for two independent maps on the same immutable source."""

import hashlib, json, os, subprocess, tempfile, unittest
from pathlib import Path
from PIL import Image

TOOL = Path(__file__).resolve().parents[1] / "godot-game-production/scripts/atlas_map.py"
BLENDER = os.environ.get("BLENDER_BIN")


@unittest.skipUnless(BLENDER, "Set BLENDER_BIN for atlas checks")
class Atlas(unittest.TestCase):
    def test_isolated_map_jobs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "work.blend"
            setup = root / "create.py"
            setup.write_text(
                """import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add()
ob=bpy.context.object
ob.name='Panel'
mat=bpy.data.materials.new('Panel finish')
ob.data.materials.append(mat)
mat.use_nodes=True
for name,col in [('Tint',(0.8,0.01,0.0,1)),('Rough',(0.25,0.25,0.25,1))]:
    node=mat.node_tree.nodes.new('ShaderNodeRGB')
    node.name=name
    node.outputs[0].default_value=col
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
""",
                encoding="utf8",
            )
            base = [
                BLENDER,
                "-b",
                "--factory-startup",
                "--disable-autoexec",
                "--python-exit-code",
                "1",
                "-P",
            ]
            subprocess.run(
                base + [setup, "--", source], check=True, timeout=90, capture_output=True
            )
            initial = hashlib.sha256(source.read_bytes()).digest()
            for kind, node in [("color", "Tint"), ("roughness", "Rough"), ("metallic", "Missing")]:
                job = root / (kind + ".json")
                job.write_text(
                    json.dumps(
                        dict(
                            objects=["Panel"],
                            uv="UVMap",
                            size=64,
                            channel=kind,
                            sources={"Panel finish": [node, "Color"]},
                        )
                    )
                )
                result = subprocess.run(
                    base + [TOOL, "--", source, job, root / kind], capture_output=True, timeout=100
                )
                self.assertEqual(hashlib.sha256(source.read_bytes()).digest(), initial)
                file = root / kind / (kind + ".png")
                if kind == "metallic":
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(file.exists())
                else:
                    self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-1600:])
                    with Image.open(file) as img:
                        r, g, b = img.convert("RGB").getpixel((31, 31))
                    if kind == "color":
                        self.assertGreater(r, 210)
                        self.assertLess(g, 60)
                    else:
                        self.assertAlmostEqual(r, 64, delta=2)
