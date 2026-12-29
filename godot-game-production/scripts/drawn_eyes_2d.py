"""Check drawn eye substitutions against named exposures and sampled pixels."""
import argparse
from collections import Counter
import json
from pathlib import Path

from eye_readability_2d import SIDES, intervals, number, require


def assess(plan, frames):
    """Require an unbroken trace and check each eye at its own exposure."""
    require(isinstance(plan, dict) and isinstance(frames, list), "plan or frames")
    n = plan.get("ticks")
    require(type(n) is int and n == len(frames) and n > 0, "ticks")
    cels = plan.get("cels")
    require(isinstance(cels, dict) and cels, "cels")
    for name, opening in cels.items():
        require(isinstance(name, str) and name.strip() and
                0 <= number(opening, name) <= 1, "cel or opening")
    limit = number(plan.get("max_step"), "max_step")
    threshold = number(plan.get("check_open"), "check_open")
    minimum = plan.get("min_core")
    require(0 < threshold <= 1 and 0 < limit <= 1, "limits")
    require(type(minimum) is int and minimum > 0, "min_core")
    require(isinstance(plan.get("visible"), dict), "visible")
    visible = {k: set().union(*intervals(plan["visible"][k], n, k)) for k in SIDES}
    keys = plan.get("keys")
    require(isinstance(keys, dict) and keys, "keys")
    for key, pair in keys.items():
        require(isinstance(key, str) and key.isascii() and key.isdecimal() and
                str(int(key)) == key and int(key) < n, "key tick")
        require(isinstance(pair, list) and len(pair) == 2, "expected pair")
        for side, cel in zip(SIDES, pair):
            if int(key) in visible[side]:
                require(isinstance(cel, str) and cel in cels, "expected cel")
            else:
                require(cel is None, "expected occlusion")
    issues, last = [], {}
    counts = {k: Counter() for k in SIDES}
    for i, record in enumerate(frames):
        require(isinstance(record, dict) and type(record.get("tick")) is int
                and record["tick"] == i, f"frame {i}")
        pair = keys.get(str(i))
        for index, side in enumerate(SIDES):
            require(side in record, f"{side} missing")
            eye = record[side]
            if (eye is not None) != (i in visible[side]):
                issues.append(dict(tick=i, eye=side, rule="visibility"))
            if eye is None:
                last.pop(side, None)
                continue
            require(isinstance(eye, dict), side)
            name = eye.get("cel")
            require(isinstance(name, str) and name in cels, "unknown cel")
            value = cels[name]
            counts[side][name] += 1
            if pair and name != pair[index]:
                issues.append(dict(tick=i, eye=side, rule="key"))
            if abs(value - last.get(side, value)) > limit + 1e-8:
                issues.append(dict(tick=i, eye=side, rule="step"))
            last[side] = value
            samples = [eye.get(k) for k in ("game", "close")]
            require(all(type(x) is int and x >= 0 for x in samples), "core counts")
            if value == 0 and any(samples):
                issues.append(dict(tick=i, eye=side, rule="closed"))
            if value >= threshold and min(samples) < minimum:
                issues.append(dict(tick=i, eye=side, rule="core"))
    return dict(ticks=n, exposure=counts, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("frames", type=Path)
    args = parser.parse_args()
    try:
        result = assess(*(json.loads(p.read_text(encoding="utf-8-sig"))
                          for p in (args.plan, args.frames)))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())