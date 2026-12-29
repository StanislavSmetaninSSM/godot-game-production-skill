"""Compare registered linear arrays of coverage or luminance for a held eye detail."""
import argparse
import json
import math
from pathlib import Path

from eye_readability_2d import number, require


def _samples(rows):
    require(isinstance(rows, list) and len(rows) >= 2, "rows")
    require(isinstance(rows[0], list) and len(rows[0]) >= 2, "columns")
    width = len(rows[0])
    for row in rows:
        require(isinstance(row, list) and len(row) == width, "rectangle")
        for value in row:
            require(0 <= number(value, "sample") <= 1, "sample range")
    return [v for row in rows for v in row]


def _energy(rows):
    """Sum squared first differences along both axes of one uniform grid."""
    return sum((b-a)**2 for row in rows for a, b in zip(row, row[1:])) + sum(
        (b-a)**2 for top, bottom in zip(rows, rows[1:]) for a, b in zip(top, bottom))


def compare(reference, observed):
    """Use matching 2D arrays in [0, 1]. For strokes use 1 for ink, 0 for background."""
    a, b = _samples(reference), _samples(observed)
    require(len(a) == len(b) and len(reference) == len(observed), "alignment")
    detail = _energy(reference)
    require(detail > 1e-12, "flat reference")
    return {
        "loss": sum(abs(x-y) for x, y in zip(a, b)) / sum(a),
        "tone": abs(sum(a)-sum(b)) / len(a),
        "contrast": math.sqrt(_energy(observed) / detail),
    }


def assess(hold, limits, rows):
    """Check every registered sample group on an inclusive hold in one view."""
    require(isinstance(hold, list) and len(hold) == 2 and all(type(x) is int for x in hold)
            and 0 <= hold[0] < hold[1], "hold")
    require(isinstance(rows, list) and len(rows) == hold[1]-hold[0]+1, "coverage")
    require(isinstance(limits, dict) and limits and "tick" not in limits, "zones")
    bounds = {}
    for zone, rules in limits.items():
        require(isinstance(zone, str) and zone.strip() and isinstance(rules, dict) and rules, "zone")
        for key, rule in rules.items():
            if key == "contrast":
                require(isinstance(rule, list) and len(rule) == 2, key)
                low, high = (number(x, key) for x in rule)
                require(0 < low <= 1 <= high, "contrast range")
            else:
                require(key in ("loss", "tone"), "unknown metric")
                low, high = 0, number(rule, key)
                require(high >= 0, "threshold")
            bounds[zone, key] = low, high
    issues = []
    for t, row in enumerate(rows, hold[0]):
        require(isinstance(row, dict) and set(row) == set(limits) | {"tick"}
                and type(row["tick"]) is int and row["tick"] == t, "tick or zones")
        for (zone, key), (low, high) in bounds.items():
            require(isinstance(row[zone], dict), "measurements")
            value = number(row[zone].get(key), key)
            require(value >= 0, "negative measurement")
            if not low <= value <= high:
                issues.append(dict(tick=t, zone=zone, rule=key))
    return {"frames": len(rows), "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        plan, rows = [json.loads(p.read_text(encoding="utf-8-sig")) for p in (args.plan, args.trace)]
        require(isinstance(plan, dict), "plan")
        report = assess(plan.get("hold"), plan.get("limits"), rows)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
