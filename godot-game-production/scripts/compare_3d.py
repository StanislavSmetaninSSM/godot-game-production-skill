"""Diagnostics for explicit masks and paired Blender snapshots. No acceptance gate."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys


def _boundary(mask):
    import numpy as np

    p = np.pad(mask, 1)
    inside = p[1:-1, :-2] & p[1:-1, 2:] & p[:-2, 1:-1] & p[2:, 1:-1]
    return mask & ~inside


def _offsets(source, target):
    """Euclidean distance to the nearest boundary pixel via a separable transform."""
    import numpy as np

    h, w = target.shape
    # Nearest marked row above or below for each column. Then minimize across
    # columns for the source samples only, in fixed-memory blocks.
    y = np.arange(h, dtype=np.int32)[:, None]
    above = np.maximum.accumulate(np.where(target, y, -8192), axis=0)
    below = np.minimum.accumulate(np.where(target, y, 8192)[::-1], axis=0)[::-1]
    vertical = np.minimum(y - above, below - y) ** 2
    row, col = np.nonzero(source)
    x = np.arange(w, dtype=np.int32)
    distances = np.empty(len(row))
    for i in range(0, len(row), 256):
        block = slice(i, i + 256)
        d2 = vertical[row[block]] + (x - col[block, None].astype(np.int32)) ** 2
        distances[block] = np.sqrt(d2.min(axis=1))
    return distances


def mask_metrics(reference, candidate):
    """Measure aligned masks without automatic translation or scaling."""
    import numpy as np

    a, b = (np.asarray(obj, dtype=bool) for obj in (reference, candidate))
    if a.ndim != 2 or a.shape != b.shape or max(a.shape) > 2048:
        raise ValueError("Use two same-size masks, at most 2048 pixels per side")
    if any(not m.any() or m.all() for m in (a, b)):
        raise ValueError("Each mask needs foreground and background")
    x, y = _boundary(a), _boundary(b)
    if max(x.sum(), y.sum()) > 100000:
        raise ValueError("Excessively fragmented outline. Check the supplied masks")
    values = np.concatenate((_offsets(x, y), _offsets(y, x)))
    return dict(
        iou=float((a & b).sum() / (a | b).sum()),
        changed_pixels=int((a ^ b).sum()),
        mean_px=float(values.mean()),
        p95_px=float(np.percentile(values, 95)),
        max_px=float(values.max()),
    )


def _mask(path):
    from PIL import Image
    import numpy as np

    with Image.open(path) as img:
        if img.format != "PNG" or max(img.size) > 2048 or img.mode not in ("1", "L", "LA", "RGBA"):
            raise ValueError("Use a grayscale or alpha PNG mask at most 2048 pixels per side")
        layer = img.getchannel("A") if "A" in img.getbands() else img.convert("L")
        return np.asarray(layer) >= 128


def _finite(v):
    return type(v) in (int, float) and math.isfinite(v)


def _points(rows, width, height):
    result = {}
    if not isinstance(rows, list):
        raise ValueError("Expected a list of landmarks")
    for row in rows:
        name, state = row["name"], row["visibility"]
        if not isinstance(name, str) or not name.strip() or name in result:
            raise ValueError("Unique landmark names required")
        if state in ("hidden", "partial"):
            result[name] = dict(visibility=state, distance_px=None)
            continue
        if state != "visible":
            raise ValueError("Use visible, hidden or partial")
        a, b = row["a"], row["b"]
        for xy in (a, b):
            if not isinstance(xy, list) or len(xy) != 2 or not all(_finite(x) for x in xy):
                raise ValueError("Expected finite [x,y] coordinates")
            if not (0 <= xy[0] < width and 0 <= xy[1] < height):
                raise ValueError("Landmark outside image")
        result[name] = dict(
            visibility=state, distance_px=math.dist(a, b), delta_px=[b[i] - a[i] for i in (0, 1)]
        )
    return result


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Duplicate JSON key")
        return obj

    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)


def _validate_timing(data):
    if type(data["frame"]) is not int:
        raise ValueError("Expected an integer frame")
    for key in ("fps", "unit_scale"):
        if key in data and (not _finite(data[key]) or data[key] <= 0):
            raise ValueError(f"Invalid {key}")
    starts = data.get("clip_start_seconds", {})
    if not isinstance(starts, dict) or not all(_finite(t) for t in starts.values()):
        raise ValueError("Invalid action start time")


def _setup(path):
    metadata = path.parent / "audit.json"
    if metadata.is_file():
        data = _json(metadata)
        if data["views"].get(path.name) != _sha(path):
            raise ValueError("Capture is missing or stale in the adjacent audit")
        _validate_timing(data)
        return (
            data["camera"],
            data["frame"],
            path.name,
            data.get("fps"),
            data.get("clip_start_seconds"),
            data.get("subjects", []),
        )


def _images(args):
    from PIL import Image
    import numpy as np

    setups = [_setup(path) for path in (args.before, args.after)]
    if all(setups) and setups[0] != setups[1]:
        raise ValueError("Different camera, frame, view, subjects or animation time basis")
    a, b = _mask(args.before), _mask(args.after)
    report = mask_metrics(a, b)
    report["status"] = "DIAGNOSTIC_ONLY" if args.aligned else "UNREGISTERED"
    report["landmarks"] = {}
    if args.points:
        report["landmarks"] = _points(_json(args.points), *reversed(a.shape))
        report["points_sha256"] = _sha(args.points)
    overlay = np.zeros((*a.shape, 3), dtype="uint8")
    overlay[a & b] = (108, 117, 130)
    overlay[a & ~b] = (255, 165, 52)
    overlay[b & ~a] = (39, 202, 242)
    return report, Image.fromarray(overlay)


def _validate(data):
    if data["schema"] != "local-model/v1" or type(data["frame"]) is not int:
        raise ValueError("Expected local-model/v1 with a frame")
    _validate_timing(data)
    for name, obj in data["objects"].items():
        if not name or not isinstance(obj["materials"], list) or not isinstance(obj["bones"], dict):
            raise ValueError("Invalid object inventory")
        for key in ("parent", "type", "armature"):
            if obj[key] is not None and not isinstance(obj[key], str):
                raise ValueError("Invalid object role")
        bounds = obj["bounds"]
        if bounds is None and obj["type"] != "MESH":
            continue
        if len(bounds) != 2 or any(len(v) != 3 or not all(map(_finite, v)) for v in bounds):
            raise ValueError("Expected two finite three-component bounds")
        if any(l > r for l, r in zip(*bounds)):
            raise ValueError("Reversed bounds")
    if not all(_finite(v) and v >= 0 for v in data["clips"].values()):
        raise ValueError("Invalid clip lengths")


def delivery_delta(before, after, tolerance):
    """Compare names, hierarchy, bindings, frame bounds and action lengths."""
    if not _finite(tolerance) or tolerance < 0:
        raise ValueError("Use a nonnegative finite tolerance in scene units")
    for data in (before, after):
        _validate(data)
    if before["frame"] != after["frame"]:
        raise ValueError("Sample the same frame")
    if not any(o["type"] == "MESH" for o in before["objects"].values()):
        raise ValueError("Missing source mesh")
    issues = []
    if before.get("fps") != after.get("fps"):
        issues.append(["fps", before.get("fps"), after.get("fps")])
    if before.get("unit_scale") != after.get("unit_scale"):
        issues.append(["unit_scale", before.get("unit_scale"), after.get("unit_scale")])
    for key in sorted(before["clips"].keys() & after["clips"].keys()):
        a, b = (data.get("clip_start_seconds", {}).get(key) for data in (before, after))
        if a != b and (a is None or b is None or abs(a - b) > 0.001):
            issues.append([key, "clip_start_seconds", a, b])
    src, dst = before["objects"], after["objects"]
    for name in sorted(src.keys() | dst.keys()):
        if name not in src or name not in dst:
            issues.append([name, "missing object" if name in src else "new object"])
            continue
        a, b = src[name], dst[name]
        for key in ("type", "parent", "armature", "bones", "materials"):
            if a[key] != b[key]:
                issues.append([name, key, a[key], b[key]])
        for key in ("uv", "shapes", "used_slots"):
            if a.get(key) != b.get(key):
                issues.append([name, key, a.get(key), b.get(key)])
        if "pivot" in a or "pivot" in b:
            if any(
                "pivot" not in o or len(o["pivot"]) != 3 or not all(map(_finite, o["pivot"]))
                for o in (a, b)
            ):
                raise ValueError("Missing or invalid pivot")
            if math.dist(a["pivot"], b["pivot"]) > tolerance:
                issues.append([name, "pivot", a["pivot"], b["pivot"]])
        x, y = a["bounds"], b["bounds"]
        if x is not None and y is not None:
            if max(abs(l - r) for av, bv in zip(x, y) for l, r in zip(av, bv)) > tolerance:
                issues.append([name, "bounds", x, y])
    for key in sorted(before["clips"].keys() | after["clips"].keys()):
        a, b = before["clips"].get(key), after["clips"].get(key)
        if a is None or b is None or abs(a - b) > 0.001:
            issues.append([key, "clip_seconds", a, b])
    return issues


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    for mode in ("masks", "delivery"):
        parser = modes.add_parser(mode)
        for key in ("before", "after", "out"):
            parser.add_argument(key, type=Path)
        if mode == "masks":
            parser.add_argument("--points", type=Path)
            parser.add_argument(
                "--aligned",
                action="store_true",
                help="Reviewer has checked camera, pose and registration",
            )
        else:
            parser.add_argument("--tolerance", type=float, default=0.0001)
    args = p.parse_args()
    image = None
    try:
        if args.before.samefile(args.after):
            raise ValueError("Use distinct files")
        if args.mode == "masks":
            report, image = _images(args)
        else:
            before, after = _json(args.before), _json(args.after)
            differences = delivery_delta(before, after, args.tolerance)
            report = dict(
                status="DIFFERENCES" if differences else "NO_LISTED_DIFFERENCES",
                differences=differences,
                tolerance=args.tolerance,
            )
        report["inputs"] = [_sha(path) for path in (args.before, args.after)]
        report["scope"] = "Diagnostic only. No artistic, runtime or release decision."
        result = json.dumps(report, indent=2, allow_nan=False)
        args.out.mkdir(parents=True, exist_ok=False)
        if image is not None:
            image.save(args.out / "overlay.png")
        (args.out / "report.json").write_text(result + "\n", encoding="utf8")
        print(result)
        return int(report["status"] == "DIFFERENCES")
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        OverflowError,
        ImportError,
    ) as error:
        print(f"Cannot compare: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
