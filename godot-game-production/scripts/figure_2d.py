"""Compare hand-marked vertical landmarks in two matching upright views."""

import argparse
import json
import math
from pathlib import Path


def _number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("expected finite pixel coordinates or tolerances")
    return value


def _measure(row):
    required = {"pose", "top", "chin", "sole"}
    if not isinstance(row, dict) or not required < row.keys() or "head_count" in row:
        raise ValueError("need pose, top, chin, sole and at least one named body level")
    if not isinstance(row["pose"], str) or not row["pose"].strip():
        raise ValueError("name the pose and view")
    top, chin, sole = (_number(row[k]) for k in ("top", "chin", "sole"))
    if not 0 <= top < chin < sole:
        raise ValueError("expected top < chin < sole in pixels from image top")
    height = sole - top
    result = {"head_count": _number(height / (chin - top))}
    for key in sorted(row.keys() - required):
        if not key.strip() or not top <= _number(row[key]) <= sole:
            raise ValueError(f"invalid level {key!r}")
        result[key] = (row[key] - top) / height
    return result


def compare(reference, sample, *, ratio_tolerance, level_tolerance):
    """Return relative head-count error and absolute differences in height fractions."""
    for limit in (ratio_tolerance, level_tolerance):
        if not 0 <= _number(limit) < 1:
            raise ValueError("expected fractional limits in [0, 1)")
    a, b = _measure(reference), _measure(sample)
    if reference["pose"] != sample["pose"] or a.keys() != b.keys():
        raise ValueError("match the view, pose and visible landmarks first")
    errors = {k: abs(b[k] - a[k]) for k in a}
    errors["head_count"] /= a["head_count"]
    outside = []
    for name, error in errors.items():
        limit = ratio_tolerance if name == "head_count" else level_tolerance
        # Subtracting two normalised levels can round an inclusive boundary up.
        if error > limit and not math.isclose(error, limit, rel_tol=1e-12):
            outside.append(name)
    return dict(reference=a, sample=b, errors=errors, outside=outside)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.measurements.read_text(encoding="utf-8-sig"))
        result = compare(**data)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, TypeError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    return int(bool(result["outside"]))


if __name__ == "__main__":
    raise SystemExit(main())
