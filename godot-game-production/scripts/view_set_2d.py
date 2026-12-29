"""Check measured upright views against a separate visibility and landmark plan."""
import argparse
import json
import math
from pathlib import Path
import re

from figure_2d import _number


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _labels(items):
    return all(isinstance(k, str) and k and k == k.strip() for k in items)


def _levels(data, hidden):
    _require(isinstance(data, dict) and {"top", "sole"} <= data.keys(), "need top and sole")
    top, sole = _number(data["top"]), _number(data["sole"])
    _require(0 <= top < sole, "invalid figure height")
    values = {}
    for key in sorted(data.keys() - {"top", "sole"}):
        y = data[key]
        if key in hidden:
            _require(y is None, f"hidden {key} requires null")
        else:
            _require(top < _number(y) < sole, f"{key} outside figure")
            values[key] = (y - top) / (sole - top)
    _require(len(values.keys() - {"chin"}) >= 2, "need two visible body levels")
    chin = values.pop("chin", None)
    values["head_count"] = _number(1 / chin) if chin is not None else None
    return values


def assess(brief, rows):
    """Return discrepancies, rejecting incomplete or incomparable observations."""
    _require(isinstance(brief, dict) and set(brief) ==
             {"master", "tolerance", "head_tolerance", "views"}, "invalid brief")
    plan, master = brief["views"], brief["master"]
    _require(isinstance(plan, dict) and len(plan) >= 2 and _labels(plan), "invalid view plan")
    _require(isinstance(master, dict) and _labels(master) and "head_count" not in master,
             "invalid master")
    levels = _levels(master, set())
    for key in ("tolerance", "head_tolerance"):
        _require(0 <= _number(brief[key]) < 1, f"bad {key}")
    _require(isinstance(rows, list) and len(rows) == len(plan), "missing or extra views")
    result, pixels, issues = {}, set(), []
    for row in rows:
        _require(isinstance(row, dict) and set(row) ==
                 {"slot", "observed", "pixels", "levels", "cues"}, "bad observation")
        slot = row["slot"]
        _require(isinstance(slot, str) and slot in plan and slot not in result
                 and row["observed"] == slot, "duplicated, unknown or wrong view")
        digest = row["pixels"]
        _require(isinstance(digest, str) and re.fullmatch("[a-f0-9]{64}", digest)
                 and digest not in pixels, f"{slot} needs a distinct pixel digest")
        pixels.add(digest)
        spec = plan[slot]
        _require(isinstance(spec, dict) and set(spec) == {"hidden", "cues"}, "invalid slot")
        hidden = spec["hidden"]
        _require(isinstance(hidden, list) and _labels(hidden) and len(set(hidden)) == len(hidden)
                 and set(hidden) <= master.keys() - {"top", "sole"}, "invalid hidden list")
        marks = row["levels"]
        _require(isinstance(marks, dict) and marks.keys() == master.keys(), "incomplete levels")
        actual = _levels(marks, set(hidden))
        result[slot] = actual
        wanted, seen = spec["cues"], row["cues"]
        _require(isinstance(wanted, dict) and wanted and _labels(wanted)
                 and isinstance(seen, dict) and wanted.keys() == seen.keys()
                 and _labels(wanted.values()) and _labels(seen.values())
                 and not (wanted.keys() & (master.keys() | {"head_count"})), "invalid cues")
        issues.extend(f"{slot}.{key}" for key in wanted if wanted[key] != seen[key])
        for key, value in actual.items():
            if value is None:
                continue
            error, limit = abs(value - levels[key]), brief["tolerance"]
            if key == "head_count":
                error /= levels[key]
                limit = brief["head_tolerance"]
            if error > limit and not math.isclose(error, limit, rel_tol=1e-12):
                issues.append(f"{slot}.{key}")
    return {"master": levels, "views": result, "issues": issues}


def _unique(pairs):
    value = dict(pairs)
    _require(len(value) == len(pairs), "duplicate key")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("rows", type=Path)
    args = parser.parse_args()
    try:
        result = assess(*(json.loads(path.read_text(encoding="utf-8-sig"),
                                     object_pairs_hook=_unique)
                          for path in (args.brief, args.rows)))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, OverflowError, ZeroDivisionError) as error:
        parser.error(str(error))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
