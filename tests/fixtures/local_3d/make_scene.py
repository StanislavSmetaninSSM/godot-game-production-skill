"""A small, original messenger fox to exercise staged profile construction."""

from math import radians
from pathlib import Path
import sys
import bpy

scripts, folder = map(Path, sys.argv[sys.argv.index("--") + 1 :])
sys.path.insert(0, str(scripts))
from form_sections import mesh_object

bpy.ops.wm.read_factory_settings(use_empty=True)
world = bpy.context.scene
world.render.fps = 24
materials = {}


def color(code):
    if code not in materials:
        rgb = [int(code[i : i + 2], 16) / 255 for i in (0, 2, 4)]
        mat = bpy.data.materials.new("Dye_" + code)
        mat.diffuse_color = [x**2.2 for x in rgb] + [1]
        mat.roughness = 0.83
        materials[code] = mat
    return materials[code]


def paint(ob, code, parent=None):
    ob.data.materials.append(color(code))
    if parent:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def oval(name, point, scale, code, angle=0, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, location=point)
    ob = bpy.context.object
    ob.name, ob.scale = name, scale
    ob.rotation_euler[1] = radians(angle)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    bpy.context.view_layer.update()
    return paint(ob, code, parent)


def profile(name, centers, radii, code, **kw):
    obj = mesh_object(name, world.collection, centers, radii, sides=16, **kw)
    obj.data.uv_layers.active.name = "UVMap"
    smooth = obj.modifiers.new("Soften bends", "SUBSURF")
    smooth.levels = smooth.render_levels = 1
    return paint(obj, code)


orange, pale, dark, jade = "EC6127", "FFE4AB", "392230", "008984"
profile(
    "Jacket",
    [(0, 0, z) for z in (0.46, 0.58, 0.82, 1.15, 1.40)],
    [(0.25, 0.21), (0.42, 0.34), (0.45, 0.37), (0.34, 0.29), (0.28, 0.24)],
    "154956",
)
oval("Collar", (0, 0, 1.34), (0.54, 0.49, 0.16), jade)
profile(
    "Scarf",
    [(-0.23, -0.4, 1.31), (-0.35, -0.42, 1.2), (-0.53, -0.44, 1.07), (-0.86, -0.39, 1.16)],
    [(0.08, 0.04), (0.13, 0.05), (0.10, 0.04), (0.14, 0.035)],
    jade,
    axis=(0, 0, 1),
)
oval("Buckle", (0.13, -0.37, 0.88), (0.118, 0.045, 0.118), "FCA637")
oval("Pin", (0.13, -0.414, 0.88), (0.055, 0.02, 0.055), pale)
oval("Head", (0, 0, 1.96), (0.748, 0.565, 0.652), orange)
for sign, label in [(-1, "L"), (1, "R")]:
    x = lambda value: sign * value
    oval("Boot" + label, (x(0.215), -0.09, 0.295), (0.18, 0.235, 0.294), dark)
    oval("Paw" + label, (x(0.413), -0.08, 0.911), (0.135, 0.20, 0.325), orange, -sign * 13)
    oval("Mitten" + label, (x(0.46), -0.13, 0.72), (0.139, 0.19, 0.16), dark)
    profile(
        "Ear" + label,
        [
            (x(0.42), 0.025, 2.24),
            (x(0.478), 0.02, 2.47),
            (x(0.58), 0.038, 2.698),
            (x(0.657), 0.025, 2.85),
        ],
        [(0.254, 0.17), (0.211, 0.178), (0.094, 0.092), (0.019, 0.023)],
        orange,
        axis=(1, 0, 0),
    )
    profile(
        "EarInset" + label,
        [(x(0.435), -0.131, 2.398), (x(0.512), -0.157, 2.53), (x(0.61), -0.05, 2.742)],
        [(0.127, 0.032), (0.103, 0.023), (0.011, 0.013)],
        dark,
        axis=(1, 0, 0),
    )
    oval("Cheek" + label, (x(0.263), -0.349, 1.752), (0.371, 0.205, 0.21), pale, -sign * 14)
    oval("Eye" + label, (x(0.277), -0.519, 2.013), (0.063, 0.044, 0.095), dark)
    oval("Spark" + label, (x(0.277) - 0.015, -0.556, 2.054), (0.016, 0.017, 0.023), "FFFFFF")
    oval("Brow" + label, (x(0.286), -0.468, 2.193), (0.086, 0.047, 0.032), pale, sign * 11)
oval("Muzzle", (0, -0.496, 1.771), (0.202, 0.188, 0.147), pale)
oval("Nose", (0, -0.667, 1.841), (0.099, 0.053, 0.062), dark)
tail = profile(
    "Tail",
    [
        (0, 0, 0),
        (0.29, 0.01, -0.16),
        (0.675, 0.025, -0.235),
        (0.925, 0.01, -0.11),
        (1.11, -0.03, 0.19),
        (1.04, -0.08, 0.55),
        (0.915, -0.086, 0.68),
    ],
    [
        (0.114, 0.11),
        (0.193, 0.171),
        (0.271, 0.244),
        (0.306, 0.283),
        (0.221, 0.203),
        (0.122, 0.115),
        (0.015, 0.014),
    ],
    orange,
    axis=(0, 0, 1),
)
tail.location = (0.18, 0.2, 0.78)
tail.data.materials.append(color(pale))
for face in tail.data.polygons:
    if 64 <= face.index < 96 or face.index == 97:
        face.material_index = 1
for frame, value in [(0, 0), (12, -0.38), (24, 0)]:
    tail.rotation_euler.y = value
    tail.keyframe_insert("rotation_euler", frame=frame)
tail.animation_data.action.name = "Swish"
world.frame_start, world.frame_end = 0, 24
world.frame_set(0)
for dest in [folder / "courier.blend", folder / "game/courier.glb"]:
    if dest.exists():
        raise FileExistsError(dest)
bpy.ops.wm.save_as_mainfile(filepath=str(folder / "courier.blend"))
bpy.ops.export_scene.gltf(
    filepath=str(folder / "game/courier.glb"),
    export_format="GLB",
    export_apply=True,
    export_animations=True,
    export_frame_range=True,
    export_anim_slide_to_zero=False,
)
