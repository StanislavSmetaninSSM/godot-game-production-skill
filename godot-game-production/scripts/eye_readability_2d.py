"""Check registered, rendered eye measurements against an independent visibility plan."""
import argparse
import json
import math
from pathlib import Path

SIDES = ("near", "far")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def number(value, where):
    require(type(value) in (int, float) and abs(value) < 1e50 and math.isfinite(value), where)
    return value


def point(value, where):
    require(isinstance(value, list) and len(value) == 2, where)
    return tuple(number(v, where) for v in value)


def intervals(ranges, n, name):
    require(isinstance(ranges, list) and ranges, name)
    end = -1
    for pair in ranges:
        require(isinstance(pair, list) and len(pair) == 2 and
                all(type(v) is int for v in pair) and end < pair[0] <= pair[1] < n, name)
        end = pair[1]
        yield range(pair[0], end+1)


def direction_error(target, offset):
    a, b = target
    x, y = offset
    if math.hypot(x, y) < 1e-8:
        return 180.
    return abs(math.degrees(math.atan2(a*y-b*x, a*x+b*y)))


def assess(plan, rows):
    """All coordinates are head-local. Count ink and pupil pixels in the final view."""
    require(isinstance(plan, dict) and set(plan) == {
        "ticks", *SIDES, "tracking", "open_level", "min_height_ratio", "min_pixels",
        "max_spacing_step", "max_error_deg"}, "plan fields")
    n = plan["ticks"]
    require(type(n) is int and n >= 2 and isinstance(rows, list) and len(rows) == n, "ticks")
    for key in ("min_height_ratio", "open_level"):
        require(0 < number(plan[key], key) <= 1, key)
    require(type(plan["min_pixels"]) is int and plan["min_pixels"] > 0, "min_pixels")
    require(0 < number(plan["max_spacing_step"], "spacing"), "spacing")
    require(0 <= number(plan["max_error_deg"], "aim") < 180, "aim")
    windows = {k:list(intervals(plan[k], n, k)) for k in (*SIDES, "tracking")}
    active = {k:set().union(*ranges) for k,ranges in windows.items()}
    issues, steps, ratios, errors = [], [], [], []
    counts = {k:[] for k in SIDES}
    last = None
    tracked = {side: set() for side in SIDES}
    pairs = set()
    for i, row in enumerate(rows):
        require(isinstance(row, dict) and type(row.get("tick")) is int and row["tick"] == i,
                f"draw {i}")
        visible, opened = {}, {}
        for side in SIDES:
            where = f"{side} at {i}"
            require(side in row, where)
            eye = row[side]
            if i not in active[side]:
                require(eye is None, where)
                continue
            require(isinstance(eye, dict), where)
            visible[side] = point(eye.get("center"), where)
            lid = number(eye.get("lid"), where)
            height = number(eye.get("height"), where)
            require(0 <= lid <= 1 and height >= 0, where)
            ink, pixels = eye.get("ink"), eye.get("pixels")
            require(type(ink) is int and type(pixels) is int and 0 <= pixels <= ink, where)
            if lid == 0 and ink:
                issues.append(dict(tick=i, eye=side, rule="residue", value=ink))
            if lid < plan["open_level"]:
                continue
            require(height > 0, where)
            opened[side] = height
            counts[side].append(pixels)
            if pixels < plan["min_pixels"]:
                issues.append(dict(tick=i, eye=side, rule="pupil", value=pixels))
            if i in active["tracking"]:
                target = point(eye.get("target"), where)
                require(math.hypot(*target) > 1e-8, where)
                error = direction_error(target, point(eye.get("offset"), where))
                errors.append(error)
                tracked[side].add(i)
                if error > plan["max_error_deg"] + 1e-7:
                    issues.append(dict(tick=i, eye=side, rule="aim", value=error))
        distance = math.dist(*visible.values()) if len(visible)==2 else None
        if distance is not None and last is not None:
            step = abs(distance-last)
            steps.append(step)
            if step > plan["max_spacing_step"] + 1e-7:
                issues.append(dict(tick=i, rule="spacing", value=step))
        last = distance
        if len(opened)==2:
            pairs.add(i)
            heights = opened.values()
            ratio = min(heights)/max(heights) if max(heights) else 0
            ratios.append(ratio)
            if ratio < plan["min_height_ratio"] - 1e-7:
                issues.append(dict(tick=i, rule="height", value=ratio))
    require(steps and pairs and all(pairs.intersection(r) for r in windows["far"]), "paired views")
    for window in windows["tracking"]:
        expected = [s for s in SIDES if active[s].intersection(window)]
        require(expected and all(tracked[s].intersection(window) for s in expected),
                "tracking coverage")
    return dict(ticks=n, paired_open=len(pairs), min_pixels={s:min(v) for s,v in counts.items()},
                max_spacing_step=max(steps), min_height_ratio=min(ratios),
                max_error_deg=max(errors), issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("draws", type=Path)
    args = parser.parse_args()
    try:
        result = assess(*(json.loads(p.read_text(encoding="utf-8-sig")) for p in (args.plan,args.draws)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
