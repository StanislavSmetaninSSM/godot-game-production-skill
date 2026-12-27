"""Compare hand-marked landmarks between registered orthographic reference views."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def _require(test, message):
    if not test:
        raise ValueError(message)


def _name(value):
    return isinstance(value, str) and value.strip() != ""


def _number(value):
    return type(value) in (int, float) and math.isfinite(value) and abs(value) <= 1e12


def _pair(value):
    return isinstance(value, list) and len(value) == 2 and all(map(_number, value))


def _map(view):
    axes = view.get("axes")
    _require(isinstance(axes, list) and len(axes) == 2 and
             all(a in ("+x", "-x", "+y", "-y", "+z", "-z") for a in axes) and
             axes[0][1] != axes[1][1], "expected two distinct signed axes")
    scale, origin = view.get("scale"), view.get("origin")
    _require(_number(scale) and scale >= 1e-9 and _pair(origin), "invalid camera registration")
    points = view.get("points")
    _require(isinstance(points, dict) and points, "missing landmarks")
    mapped = {}
    for name, point in points.items():
        _require(_name(name) and _pair(point), "expected named pixel coordinate pairs")
        mapped[name] = {a[1]: (p-o) * (1 if a[0] == "+" else -1) / scale
                        for a, p, o in zip(axes, point, origin)}
    return mapped


def compare(record):
    """Evaluate the declared common-axis checks only, without fitting any view."""
    _require(isinstance(record, dict) and _name(record.get("pose")), "identify one pose")
    views, checks = record.get("views"), record.get("checks")
    _require(isinstance(views, list) and len(views) >= 2, "at least two views required")
    _require(isinstance(checks, list) and checks, "declare landmark checks before comparison")
    mapped = {}
    for view in views:
        _require(isinstance(view, dict) and _name(view.get("id")), "expected view ID")
        _require(view["id"] not in mapped, "duplicate view")
        mapped[view["id"]] = _map(view)
    rows, seen, used, conflicts = [], set(), set(), []
    for index, check in enumerate(checks):
        _require(isinstance(check, list) and len(check) == 5 and all(map(_name, check[:4])),
                 "expected [landmark, view A, view B, axis, tolerance]")
        point, a, b, axis, tolerance = check
        _require(a != b and _number(tolerance) and tolerance >= 0, "invalid pair or tolerance")
        key = point, frozenset((a, b)), axis
        _require(key not in seen, "duplicate check")
        seen.add(key)
        used.update((a, b))
        try:
            x, y = (mapped[v][point][axis] for v in (a, b))
        except KeyError as error:
            raise ValueError(f"missing view, point or shared axis at check {index}") from error
        delta = y - x
        if abs(delta) > tolerance and not math.isclose(abs(delta), tolerance, rel_tol=1e-12):
            conflicts.append(index)
        rows.append(dict(check=check, first=x, second=y, delta=delta))
    _require(used == mapped.keys(), "uncompared view")
    return dict(pose=record["pose"], measurements=rows, conflicts=conflicts)


def _unique(pairs):
    result = dict(pairs)
    _require(len(result) == len(pairs), "duplicate JSON key")
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("measurements", type=Path)
    args = cli.parse_args()
    try:
        data = args.measurements.read_bytes()
        report = compare(json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique))
        report["input_sha256"] = hashlib.sha256(data).hexdigest()
        print(json.dumps(report, indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        cli.error(str(exc))
    return int(bool(report["conflicts"]))


if __name__ == "__main__":
    raise SystemExit(main())
