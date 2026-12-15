"""Bake one material channel from a trusted, frozen Blender copy. See 3d/surfaces.md."""

import hashlib
import json
from pathlib import Path
import sys

import bpy


def signature(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def binding(material, source, channel):
    """Resolve an explicit scalar or color output before changing any material."""
    if not material.use_nodes or material.library or material.node_tree.library:
        raise ValueError(f"Expected local node material {material.name}")
    tree = material.node_tree
    output = tree.get_output_node("CYCLES")
    if (
        not output
        or not isinstance(source, list)
        or len(source) != 2
        or not all(isinstance(v, str) and v for v in source)
    ):
        raise ValueError("Supply a material output and one [node, socket] pair per material")
    node = tree.nodes[source[0]]
    socket = node.outputs[source[1]]
    if socket.type not in ("VALUE", "RGBA") or (channel == "color" and socket.type != "RGBA"):
        raise ValueError("Expected color or scalar data, not a shader")
    return tree, output, socket


def bake(source, config, out):
    if not bpy.app.background or bpy.context.preferences.filepaths.use_scripts_auto_execute:
        raise ValueError("Use a fresh background process with --disable-autoexec")
    source = source.resolve(strict=True)
    if source.suffix.lower() != ".blend" or out.exists():
        raise ValueError("Use a saved .blend and a new output folder")
    raw = config.read_bytes()
    job = json.loads(raw)
    if set(job) != {"objects", "uv", "channel", "size", "sources"}:
        raise ValueError("Unexpected job fields")
    names, uv, kind, size, sources = (
        job[k] for k in ("objects", "uv", "channel", "size", "sources")
    )
    if (
        not isinstance(names, list)
        or not names
        or not all(type(x) is str and x for x in names)
        or len(names) != len(set(names))
        or type(uv) is not str
        or not uv
        or not isinstance(sources, dict)
        or type(size) is not int
        or not 16 <= size <= 8192
        or kind not in ("color", "metallic", "roughness", "occlusion")
    ):
        raise ValueError("Invalid mesh list, UV name, size, sources or channel")
    before = signature(source)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    ctx = bpy.context
    if ctx.mode != "OBJECT":
        raise ValueError("Save the copy in object mode")
    bpy.ops.object.select_all(action="DESELECT")
    materials = {}
    objects = [ctx.view_layer.objects[name] for name in names]
    for ob in objects:
        if (
            ob.type != "MESH"
            or ob.modifiers
            or ob.hide_render
            or not ob.visible_get()
            or ob.hide_select
            or ob.library
            or not ob.data.polygons
            or not ob.material_slots
        ):
            raise ValueError(f"Expected a visible, local frozen mesh with materials: {ob.name}")
        layer = ob.data.uv_layers[uv]
        layer.active_render = True
        ob.data.uv_layers.active = layer
        for poly in ob.data.polygons:
            mat = ob.material_slots[poly.material_index].material
            if not mat:
                raise ValueError("Remove empty material assignments")
            materials[mat.name] = mat
        ob.select_set(True)
    if set(materials) != set(sources) or set(ctx.selected_objects) != set(objects):
        raise ValueError("Selection or assigned material list differs from job")
    ctx.view_layer.objects.active = objects[0]
    slots = [binding(mat, sources[key], kind) for key, mat in materials.items()]
    out.mkdir(parents=True, exist_ok=False)
    image = bpy.data.images.new("Delivery map", width=size, height=size, alpha=False)
    image.colorspace_settings.name = "sRGB" if kind == "color" else "Non-Color"
    for tree, output, socket in slots:
        emit = tree.nodes.new("ShaderNodeEmission")
        tree.links.new(socket, emit.inputs["Color"])
        tree.links.new(emit.outputs[0], output.inputs["Surface"])
        target = tree.nodes.new("ShaderNodeTexImage")
        target.image = image
        tree.nodes.active = target
    ctx.scene.render.engine = "CYCLES"
    ctx.scene.cycles.device = "CPU"
    ctx.scene.cycles.samples = 1
    result = bpy.ops.object.bake(
        type="EMIT",
        target="IMAGE_TEXTURES",
        uv_layer=uv,
        use_clear=True,
        use_selected_to_active=False,
        margin=max(1, size // 256),
    )
    if "FINISHED" not in result or not image.is_dirty:
        raise RuntimeError("No finished map")
    path = out / (kind + ".png")
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    if signature(source) != before:
        raise RuntimeError("Source changed")
    report = dict(
        source_sha256=before,
        job_sha256=hashlib.sha256(raw).hexdigest(),
        blender=bpy.app.version_string,
        map=path.name,
        sha256=signature(path),
        size=size,
    )
    (out / "map.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    bake(*(Path(p).absolute() for p in sys.argv[sys.argv.index("--") + 1 :]))
