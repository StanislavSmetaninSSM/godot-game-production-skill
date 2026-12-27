"""Inspect a trusted local file in a disposable, background Blender process."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ANGLES = {
    "front": (0, -1, 0),
    "side": (1, 0, 0),
    "rear": (0, 1, 0),
    "quarter": (0.72, -1, 0.24),
    "high": (1, -1, 1.4142),
    "low": (-1, -1, -1.4142),
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def describe(obj, graph):
    row = dict(
        type=obj.type,
        parent=obj.parent.name if obj.parent else None,
        armature=None,
        materials=[],
        bones={},
        bounds=None,
        pivot=list(obj.matrix_world.translation),
    )
    if obj.type == "ARMATURE":
        row["bones"] = {
            bone.name: bone.parent.name if bone.parent else None for bone in obj.data.bones
        }
    if obj.type == "MESH":
        rig = obj.find_armature()
        row["armature"] = rig.name if rig else None
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            if not mesh.vertices or not mesh.polygons:
                raise ValueError("No evaluated faces on " + obj.name)
            row["materials"] = [
                slot.material.name if slot.material else None for slot in evaluated.material_slots
            ]
            row["used_slots"] = (
                sorted({p.material_index for p in mesh.polygons}) if row["materials"] else []
            )
            lo, hi = [math.inf] * 3, [-math.inf] * 3
            for vert in mesh.vertices:
                point = evaluated.matrix_world @ vert.co
                for i, value in enumerate(point):
                    if not math.isfinite(value):
                        raise ValueError("Nonfinite coordinate on " + obj.name)
                    lo[i], hi[i] = min(value, lo[i]), max(value, hi[i])
            row.update(
                bounds=[lo, hi],
                vertices=len(mesh.vertices),
                triangles=sum(len(p.vertices) - 2 for p in mesh.polygons),
                uv=[layer.name for layer in mesh.uv_layers],
                groups=[group.name for group in obj.vertex_groups],
                shapes=list(obj.data.shape_keys.key_blocks.keys()) if obj.data.shape_keys else [],
            )
        finally:
            evaluated.to_mesh_clear()
    return row


def contact(scene, graph, pair):
    from mathutils.bvhtree import BVHTree

    if pair[0] == pair[1]:
        raise ValueError("Select two different meshes")
    samples, trees = [], []
    for name in pair:
        obj = scene.objects.get(name)
        if obj is None or obj.type != "MESH":
            raise ValueError(f"Missing mesh {name}")
        item = obj.evaluated_get(graph)
        mesh = item.to_mesh()
        try:
            points = [item.matrix_world @ v.co for v in mesh.vertices]
            mesh.calc_loop_triangles()
            if len(mesh.loop_triangles) > 250000:
                raise ValueError("Narrow the scope of the contact check")
            triangles = []
            used = set()
            for tri in mesh.loop_triangles:
                ids = tuple(tri.vertices)
                a, b, c = (points[index] for index in ids)
                area_squared = (b - a).cross(c - a).length_squared
                if math.isfinite(area_squared) and area_squared > 0:
                    triangles.append(ids)
                    used.update(ids)
            if not triangles:
                raise ValueError("No usable contact surface on " + name)
            trees.append(BVHTree.FromPolygons(points, triangles, all_triangles=True))
            stride = max(1, math.ceil(len(used) / 2048))
            samples.append([points[index] for index in sorted(used)[::stride]])
        finally:
            item.to_mesh_clear()
    distances = [trees[1 - i].find_nearest(p)[3] for i in range(2) for p in samples[i]]
    if any(d is None for d in distances):
        raise ValueError("Unusable surface in contact pair")
    return dict(
        pair=pair,
        triangle_intersections=len(trees[0].overlap(trees[1])),
        sampled_gap_upper_bound=min(distances),
        samples=len(distances),
    )


def renderable_objects(branch):
    """Collect objects having at least one visible path in this view layer."""
    if (
        branch.exclude
        or branch.holdout
        or branch.indirect_only
        or branch.hide_viewport
        or branch.collection.hide_render
        or branch.collection.hide_viewport
    ):
        return
    yield from branch.collection.objects
    for child in branch.children:
        yield from renderable_objects(child)


def require_names(scene, settings):
    for kind, expected, available in [
        ("object", settings.expect_object, scene.objects),
        ("material", settings.expect_material, bpy.data.materials),
        ("collection", settings.expect_collection, bpy.data.collections),
        ("subject", settings.only, scene.objects),
    ]:
        if len(expected) != len(set(expected)) or any(not name.strip() for name in expected):
            raise ValueError("Duplicate or empty " + kind)
        if not expected:
            continue
        counts = dict.fromkeys(expected, 0)
        for item in available:
            if item.name in counts:
                counts[item.name] += 1
        if any(count > 1 for count in counts.values()):
            raise ValueError("Ambiguous " + kind + " name across libraries")
        missing = [name for name in expected if not counts[name]]
        if missing:
            raise ValueError("Missing " + kind + ": " + repr(missing))
    if settings.only:
        layer = bpy.context.view_layer
        included = set(renderable_objects(layer.layer_collection))
        for name in settings.only:
            obj = scene.objects[name]
            if (
                obj.type != "MESH"
                or obj not in included
                or obj.hide_render
                or not obj.visible_get(view_layer=layer)
                or not obj.visible_camera
                or obj.is_instancer
                or obj.is_holdout
            ):
                raise ValueError("Expected visible, non-instancing subject mesh: " + name)
        # Isolate rendering only after the full inventory and contact measurements.
        for obj in scene.objects:
            if obj.name not in settings.only and obj.type not in {"CAMERA", "LIGHT"}:
                obj.hide_render = True


def capture(scene, settings, out):
    # A private diagnostic render in a fresh process. No changes are saved.
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.device = "CPU"
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = scene.render.resolution_y = settings.size
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.use_border = False
    scene.render.use_compositing = False
    scene.render.use_sequencer = False
    scene.render.use_multiview = False
    scene.render.use_motion_blur = False
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.hide_render = True
    scene.world = bpy.data.worlds.new("Audit sky")
    scene.world.color = (0.34, 0.34, 0.34)
    for layer in scene.view_layers:
        layer.use = layer == bpy.context.view_layer
    if settings.appearance:
        bpy.context.view_layer.material_override = None
        scene.cycles.samples = 16
        scene.cycles.seed = 0
        scene.cycles.use_animated_seed = False
        scene.cycles.use_adaptive_sampling = False
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 4
        scene.cycles.transmission_bounces = 4
        scene.cycles.volume_bounces = 0
        scene.cycles.transparent_max_bounces = 8
        scene.cycles.sample_clamp_direct = 0
        scene.cycles.sample_clamp_indirect = 0
        scene.cycles.film_transparent_glass = False
        scene.render.image_settings.color_management = "FOLLOW_SCENE"
        scene.display_settings.display_device = "sRGB"
        scene.view_settings.view_transform = "Standard"
        if hasattr(scene.view_settings, "use_white_balance"):
            scene.view_settings.use_white_balance = False
        scene.view_settings.look = "None"
        scene.view_settings.use_curve_mapping = False
        scene.render.use_stamp = False
        scene.render.dither_intensity = 0
        scene.render.use_freestyle = False
        scene.render.use_simplify = False
    else:
        mat = bpy.data.materials.new("Audit gray")
        mat.diffuse_color = (0.55, 0.55, 0.55, 1)
        bpy.context.view_layer.material_override = mat
    cam = bpy.data.objects.new("Audit view", bpy.data.cameras.new("Audit lens"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = settings.span
    cam.data.clip_start, cam.data.clip_end = settings.span * 0.001, settings.span * 12
    center = Vector(settings.center)
    light = bpy.data.objects.new("Audit key", bpy.data.lights.new("Audit sun", "SUN"))
    scene.collection.objects.link(light)
    light.data.energy = 2.2
    light.rotation_euler = Vector((0.6, 0.8, -1.2)).to_track_quat("-Z", "Y").to_euler()
    results = {}
    for view in settings.views:
        direction = Vector(ANGLES[view]).normalized()
        cam.location = center + direction * (settings.span * 4)
        cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        file = out / (view + ".png")
        scene.render.filepath = str(file)
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("No image for " + view)
        results[file.name] = digest(file)
    return results


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--frame", type=int, default=1)
    parser.add_argument("--center", type=float, nargs=3)
    parser.add_argument("--span", type=float)
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--pair", action="append", nargs=2, default=[])
    parser.add_argument("--views", choices=ANGLES, nargs="+", default=[])
    parser.add_argument("--appearance", action="store_true")
    parser.add_argument("--only", action="append", default=[], metavar="MESH")
    for kind in ("object", "material", "collection"):
        parser.add_argument("--expect-" + kind, action="append", default=[])
    args = parser.parse_args(argv)
    if (args.appearance or args.only) and not args.views:
        parser.error("Named and material renders need explicit views")
    if not bpy.app.background or bpy.context.preferences.filepaths.use_scripts_auto_execute:
        parser.error("Run in a new background Blender process with --disable-autoexec")
    if args.views and (
        not args.center
        or not args.span
        or args.span <= 0
        or not all(map(math.isfinite, [*args.center, args.span]))
        or not 64 <= args.size <= 2048
        or len(set(args.views)) != len(args.views)
    ):
        parser.error("Views need a finite center, positive span, unique names and size 64..2048")
    path = args.source.resolve(strict=True)
    out = args.out.resolve()
    file_hash = digest(path)
    out.mkdir(parents=True, exist_ok=False)
    ext = path.suffix.lower()
    if ext == ".blend":
        result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    elif ext == ".glb":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        result = bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        parser.error("Expected .blend or .glb")
    if "FINISHED" not in result:
        raise RuntimeError("Cannot open " + str(path))
    scene = bpy.context.scene
    scene.frame_set(args.frame)
    graph = bpy.context.evaluated_depsgraph_get()
    rows = {
        ob.name: describe(ob, graph)
        for ob in scene.objects
        if ob.type in ("MESH", "ARMATURE", "EMPTY", "CURVE", "CURVES", "FONT", "SURFACE")
    }
    if not any(item["type"] == "MESH" for item in rows.values()):
        raise ValueError("No mesh in active scene")
    fps = scene.render.fps / scene.render.fps_base
    clips = {a.name: (a.frame_range[1] - a.frame_range[0]) / fps for a in bpy.data.actions}
    data = dict(
        schema="local-model/v1",
        sha256=file_hash,
        file=path.name,
        frame=args.frame,
        blender=bpy.app.version_string,
        fps=fps,
        scene=scene.name,
        objects=rows,
        clips=clips,
        units=scene.unit_settings.system,
        unit_scale=scene.unit_settings.scale_length,
        contacts=[contact(scene, graph, pair) for pair in args.pair],
        clip_start_seconds={a.name: a.frame_range[0] / fps for a in bpy.data.actions},
        camera=None,
        views={},
        scope="Active scene. Inspect visibility, poses and materials separately.",
    )
    require_names(scene, args)
    if args.only or args.appearance:
        data["subjects"] = sorted(args.only)
    if args.expect_object or args.expect_collection or args.expect_material:
        data["required_names"] = dict(
            objects=args.expect_object,
            collections=args.expect_collection,
            materials=args.expect_material,
        )
    if args.views:
        data["camera"] = dict(center=args.center, span=args.span, size=args.size, recipe="ortho-v1")
        if args.appearance:
            data["camera"]["recipe"] = "material-v1"
            data["camera"]["script_sha256"] = digest(Path(__file__))
        data["views"] = capture(scene, args, out)
    if digest(path) != file_hash:
        raise RuntimeError("Source changed during inspection")
    (out / "audit.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1 :])
