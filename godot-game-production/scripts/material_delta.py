"""Compare two source-bound Blender material captures. No automatic visual verdict."""

import argparse
import json
import hashlib
import io
import math
from pathlib import Path
import sys

from godot_probe import strict_json, require


def hashfile(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1048576):
            h.update(block)
    return h.hexdigest()


def read(source, folder, view):
    import numpy as np
    from PIL import Image

    audit = folder / "audit.json"
    raw = audit.read_bytes()
    data = strict_json(raw.decode("utf8"))
    require(
        data["schema"] == "local-model/v1"
        and data["file"] == source.name
        and hashfile(source) == data["sha256"],
        "Source or identity changed",
    )
    camera = data["camera"]
    require(
        isinstance(camera, dict) and camera["recipe"] == "material-v1", "Material preview required"
    )
    script = camera["script_sha256"]
    require(
        isinstance(script, str)
        and len(script) == 64
        and all(c in "0123456789abcdef" for c in script),
        "Missing capture script identity",
    )
    span = camera["span"]
    center = camera["center"]
    size = camera["size"]
    require(
        type(size) is int
        and 64 <= size <= 2048
        and isinstance(center, list)
        and len(center) == 3
        and all(type(n) in (int, float) and math.isfinite(n) for n in [span, *center])
        and span > 0,
        "Invalid camera",
    )
    names = data["subjects"]
    require(
        isinstance(names, list)
        and all(isinstance(name, str) and name.strip() for name in names)
        and names == sorted(set(names))
        and isinstance(data["objects"], dict)
        and all(data["objects"][name]["type"] == "MESH" for name in names),
        "Invalid subject list",
    )
    require(
        type(data["frame"]) is int
        and type(data["fps"]) in (int, float)
        and data["fps"] > 0
        and type(data["unit_scale"]) in (int, float)
        and data["unit_scale"] > 0
        and isinstance(data["blender"], str)
        and data["blender"],
        "Invalid capture context",
    )
    png = view + ".png"
    payload = (folder / png).read_bytes()
    require(hashlib.sha256(payload).hexdigest() == data["views"][png], "Capture digest mismatch")
    with Image.open(io.BytesIO(payload)) as image:
        require(
            image.format == "PNG"
            and image.mode == "RGBA"
            and image.size == (size, size)
            and getattr(image, "n_frames", 1) == 1,
            "Expected RGBA still at audited resolution",
        )
        pixels = np.asarray(image, dtype=np.float32) / 255
    require(np.any(pixels[:, :, 3]), "Empty foreground")
    rgb = pixels[:, :, :3]
    rgb[:] = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    rgb *= pixels[:, :, 3:4]
    settings = {k: data[k] for k in ("camera", "subjects", "frame", "fps", "unit_scale", "blender")}
    return (
        pixels,
        settings,
        dict(
            source=data["sha256"], audit=hashlib.sha256(raw).hexdigest(), image=data["views"][png]
        ),
    )


def run(a):
    import numpy as np
    from PIL import Image

    require(
        not (a.original / "audit.json").samefile(a.imported / "audit.json")
        and not (a.original / (a.view + ".png")).samefile(a.imported / (a.view + ".png")),
        "Capture each input in a separate fresh process and directory",
    )
    left, first, one = read(a.source, a.original, a.view)
    right, second, two = read(a.model, a.imported, a.view)
    require(first == second, "Different cameras, subjects, time, scale or Blender version")
    mask = (left[:, :, 3] > 0) | (right[:, :, 3] > 0)
    delta = np.max(np.abs(left - right), axis=2)
    values = delta[mask]
    report = dict(
        status="REVIEW_REQUIRED",
        metric="max absolute linear premultiplied RGBA delta, foreground union",
        view=a.view,
        settings=first,
        inputs=[one, two],
        foreground_pixels=int(mask.sum()),
        mean=float(values.mean()),
        peak=float(values.max()),
        fraction_above_002=float((values > 0.02).mean()),
    )
    a.out.mkdir(parents=True, exist_ok=False)
    diff = a.out / "difference.png"
    Image.fromarray(np.rint(255 * delta).astype("uint8")).save(diff)
    report["difference_sha256"] = hashfile(diff)
    body = json.dumps(report, allow_nan=False, indent=2)
    (a.out / "report.json").write_text(body + "\n", encoding="utf8")
    print(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "original", "model", "imported", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--view", required=True, choices=["front", "side", "rear", "quarter", "high", "low"]
    )
    try:
        run(parser.parse_args())
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        OverflowError,
        ImportError,
        RecursionError,
    ) as err:
        print(str(err), file=sys.stderr)
        sys.exit(2)
