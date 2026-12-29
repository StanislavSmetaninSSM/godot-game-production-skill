"""Check a registered iris against one held profile and track its entry and exit."""
import argparse
import json
from pathlib import Path

from eye_readability_2d import number, require


FIELDS = ("left", "right", "height", "pupil", "gap")


def measure(row):
    """Return the central chord and pupil anchor in the same local coordinate system."""
    require(isinstance(row, dict), "measurement")
    values = {k: number(row.get(k), k) for k in FIELDS}
    values["width"] = values["right"] - values["left"]
    require(values["width"] > 0 and values["height"] > 0 and values["gap"] >= 0, "extent")
    require(values["left"] <= values["pupil"] <= values["right"], "pupil outside chord")
    return values


def assess(plan, rows):
    """Require every exposure, including one tick on each side of the held pose."""
    require(isinstance(plan, dict) and isinstance(rows, list), "inputs")
    n = plan.get("ticks")
    require(type(n) is int and n == len(rows) and n >= 4, "coverage")
    hold = plan.get("hold")
    require(isinstance(hold, list) and len(hold) == 2 and all(type(t) is int for t in hold)
            and 0 < hold[0] < hold[1] < n - 1, "hold")
    ref = measure(plan.get("reference"))
    limits = plan.get("limits")
    require(isinstance(limits, dict) and set(limits) == set(ref), "limits")
    require(all(number(v, "limit") >= 0 for v in limits.values()), "negative limit")
    step = number(plan.get("max_step"), "max_step")
    floor = plan.get("min_native")
    require(step > 0 and type(floor) is int and floor > 0, "step or native")
    peak = {key: 0 for key in ref}
    worst = 0
    previous = None
    issues = []
    for tick, row in enumerate(rows):
        require(isinstance(row, dict) and type(row.get("tick")) is int and row["tick"] == tick, "order")
        core = row.get("native")
        require(type(core) is int and core >= 0, "native count")
        if core < floor:
            issues.append(dict(tick=tick, rule="native"))
        pupil = number(row.get("pupil"), "pupil")
        if previous is not None:
            distance = abs(pupil - previous)
            worst = max(worst, distance)
            if distance > step:
                issues.append(dict(tick=tick, rule="step"))
        previous = pupil
        if hold[0] <= tick <= hold[1]:
            visible = measure(row)
            for key, target in ref.items():
                error = abs(visible[key] - target)
                peak[key] = max(peak[key], error)
                if error > limits[key] + 1e-8:
                    issues.append(dict(tick=tick, rule=key))
    return dict(ticks=n, held=hold[1]-hold[0]+1, max_error=peak, peak_step=worst,
                min_native=min(row["native"] for row in rows), issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        report = assess(*(json.loads(p.read_text(encoding="utf-8-sig"))
                          for p in (args.plan, args.trace)))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
