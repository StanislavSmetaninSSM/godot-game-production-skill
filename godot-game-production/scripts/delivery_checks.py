"""Local PNG and GLB delivery diagnostics. No rendering or external resource reads."""

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys
import zlib

import model_artifact
from godot_probe import require, strict_json


def png(path, width, height):
    from PIL import Image

    data = path.read_bytes()
    require(data.startswith(b"\x89PNG\r\n\x1a\n"), "not PNG")
    try:
        image = Image.open(io.BytesIO(data))
    except Image.DecompressionBombError as exc:
        raise ValueError("PNG too large for inspection") from exc
    with image as im:
        require(im.format == "PNG" and im.size == (width, height), "declared size mismatch")
        require(getattr(im, "n_frames", 1) == 1, "expected one still")
        im.load()
    # A decoder may stop after the final row even if the zlib trailer is absent.
    decoder = zlib.decompressobj()
    remaining = width * height * 8 + height * 7  # RGBA16 and at most seven interlace passes.
    pos = 8
    while True:
        require(pos + 12 <= len(data), "truncated PNG")
        length, kind = struct.unpack_from(">I4s", data, pos)
        end = pos + 8 + length
        require(end + 4 <= len(data), "truncated chunk")
        require(
            zlib.crc32(data[pos + 4 : end]) == struct.unpack_from(">I", data, end)[0], "bad PNG CRC"
        )
        if kind == b"IDAT":
            part = data[pos + 8 : end]
            while part:
                remaining -= len(decoder.decompress(part, 1024 * 1024))
                require(remaining >= 0 and not decoder.unused_data, "bad compressed PNG size")
                part = decoder.unconsumed_tail
        if kind == b"IEND":
            require(decoder.eof, "incomplete PNG stream")
            require(length == 0 and end + 4 == len(data), "bad PNG end")
            break
        pos = end + 4
    return dict(size=[width, height], sha256=hashlib.sha256(data).hexdigest())


def obj(value, field):
    require(isinstance(value, dict), f"expected object: {field}")
    return value


def table(doc, key):
    rows = doc.get(key, [])
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows), f"invalid {key}")
    return rows


def index(row, key, rows):
    value = row.get(key)
    require(type(value) is int and 0 <= value < len(rows), f"invalid {key} reference")
    return value


def factor(v, low=0, high=1):
    require(
        type(v) in (float, int) and low <= v <= high and math.isfinite(v), "invalid numeric factor"
    )
    return v


def vector(v, n, high=1):
    require(isinstance(v, list) and len(v) == n, f"expected {n} components")
    for x in v:
        factor(x, 0, high)


def positive(v):
    require(factor(v, 0, math.inf) > 0, "expected positive value")
    return v


def lighting(doc):
    extensions = obj(doc.get("extensions", {}), "extensions")
    lights = table(obj(extensions.get("KHR_lights_punctual", {}), "punctual lights"), "lights")
    for light in lights:
        kind = light.get("type")
        require(kind in ("point", "spot", "directional"), "unknown light")
        vector(light.get("color", [1] * 3), 3)
        factor(light.get("intensity", 1), 0, math.inf)
        if "range" in light:
            positive(light["range"])
        if kind == "spot":
            spot = obj(light.get("spot", {}), "spot")
            inner = factor(spot.get("innerConeAngle", 0), 0, math.pi / 2)
            outer = factor(spot.get("outerConeAngle", math.pi / 4), 0, math.pi / 2)
            require(inner < outer, "invalid cone")
    cameras = table(doc, "cameras")
    for cam in cameras:
        kind = cam.get("type")
        require(kind in ("perspective", "orthographic"), "unknown projection")
        lens = obj(cam.get(kind), kind)
        if kind == "perspective":
            near = positive(lens.get("znear"))
            positive(lens.get("yfov"))
            if "aspectRatio" in lens:
                positive(lens["aspectRatio"])
        else:
            near = factor(lens.get("znear"), 0, math.inf)
            for k in ("xmag", "ymag"):
                positive(lens.get(k))
            require("zfar" in lens, "missing far plane")
        if "zfar" in lens:
            require(positive(lens["zfar"]) > near, "invalid far plane")
    return lights, cameras


def appearance(doc):
    materials = table(doc, "materials")
    textures = table(doc, "textures")
    images = table(doc, "images")
    samplers = table(doc, "samplers")
    views = table(doc, "bufferViews")
    for image in images:
        require(("uri" in image) != ("bufferView" in image), "expected one image source")
        if "uri" in image:
            require(isinstance(image["uri"], str) and image["uri"].strip(), "missing image URI")
        else:
            index(image, "bufferView", views)
            require(
                isinstance(image.get("mimeType"), str) and image["mimeType"].startswith("image/"),
                "missing image type",
            )
    for tex in textures:
        sources = [tex] if "source" in tex else []
        for key, extension in obj(tex.get("extensions", {}), "texture extensions").items():
            if key in (
                "KHR_texture_basisu",
                "EXT_texture_webp",
                "EXT_texture_avif",
                "MSFT_texture_dds",
            ):
                sources.append(obj(extension, key))
        require(sources, "missing or unsupported texture source")
        for source in sources:
            index(source, "source", images)
        if "sampler" in tex:
            index(tex, "sampler", samplers)
    for mat in materials:
        pbr = obj(mat.get("pbrMetallicRoughness", {}), "pbr")
        vector(pbr.get("baseColorFactor", [1] * 4), 4)
        for k in ("metallicFactor", "roughnessFactor"):
            factor(pbr.get(k, 1))
        vector(mat.get("emissiveFactor", [0] * 3), 3)
        ex = obj(mat.get("extensions", {}), "material extensions")
        emission = obj(ex.get("KHR_materials_emissive_strength", {}), "emissive strength")
        factor(emission.get("emissiveStrength", 1), 0, math.inf)
        for owner, slots in [
            (pbr, ("baseColorTexture", "metallicRoughnessTexture")),
            (mat, ("normalTexture", "occlusionTexture", "emissiveTexture")),
        ]:
            for slot in slots:
                if slot in owner:
                    info = obj(owner[slot], slot)
                    index(info, "index", textures)
                    if slot == "occlusionTexture":
                        factor(info.get("strength", 1))
    meshes = table(doc, "meshes")
    bindings = []
    for mesh in meshes:
        bindings.append(
            [
                index(primitive, "material", materials) if "material" in primitive else None
                for primitive in mesh["primitives"]
            ]
        )
    lights, cameras = lighting(doc)
    nodes = table(doc, "nodes")
    for node in nodes:
        for field, items in [("camera", cameras), ("mesh", meshes)]:
            if field in node:
                index(node, field, items)
        ex = obj(node.get("extensions", {}), "node extensions")
        if "KHR_lights_punctual" in ex:
            index(obj(ex["KHR_lights_punctual"], "light binding"), "light", lights)
    return dict(
        materials=materials,
        bindings=bindings,
        images=images,
        samplers=samplers,
        textures=textures,
        cameras=cameras,
        lights=lights,
        nodes=nodes,
        animations=table(doc, "animations"),
    )


def snapshot(root, model):
    baseline = model_artifact.inspect_model(root, model)
    path, _ = model_artifact._resolve_model(model_artifact._resolve_project_root(root), model)
    data = model_artifact._read_glb(path)
    require(hashlib.sha256(data).hexdigest() == baseline["sha256"], "GLB changed during inspection")
    size = struct.unpack_from("<I", data, 12)[0]
    doc = strict_json(data[20 : 20 + size].decode("utf8"))
    return baseline, appearance(doc)


def compare(root, model, against):
    inspection, properties = snapshot(root, model)
    result = dict(inspection=inspection, properties=properties)
    if against is not None:
        baseline, earlier = snapshot(root, against)
        result["baseline"] = baseline
        result["same_file_bytes"] = baseline["sha256"] == inspection["sha256"]
        result["changed"] = [key for key, value in properties.items() if earlier[key] != value]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="kind", required=True)
    frame = subs.add_parser("png")
    frame.add_argument("path", type=Path)
    frame.add_argument("width", type=int)
    frame.add_argument("height", type=int)
    asset = subs.add_parser("glb")
    asset.add_argument("root", type=Path)
    asset.add_argument("model")
    asset.add_argument("--against")
    args = parser.parse_args()
    try:
        result = (
            png(args.path, args.width, args.height)
            if args.kind == "png"
            else compare(args.root, args.model, args.against)
        )
        result["scope"] = "Diagnostic only. Visual and runtime checks remain separate."
        print(json.dumps(result, allow_nan=False))
        return int(result.get("same_file_bytes") is False)
    except (
        OSError,
        SyntaxError,
        zlib.error,
        ValueError,
        TypeError,
        OverflowError,
        ImportError,
        RecursionError,
        model_artifact.ArtifactMalformed,
        model_artifact.ArtifactUnavailable,
    ) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
