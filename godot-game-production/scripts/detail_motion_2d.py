"""Audit declared local scalar tracks, independent of root motion and render pacing."""
import argparse
import json
import math
from pathlib import Path

EPS = 1e-8
WIDTHS = {"moves": 6, "blinks": 5, "bounds": 5}


def require(condition, context):
    if not condition:
        raise ValueError(str(context))


def number(value):
    require(type(value) in (float, int) and abs(value) < 1e100 and math.isfinite(value), value)
    return value


def assess(plan, rows):
    """Return measurements and failures for inclusive zero-based ranges."""
    require(isinstance(plan, dict) and set(plan) == {"ticks", *WIDTHS}, "plan keys")
    n = plan["ticks"]
    require(isinstance(rows, list) and type(n) is int and n == len(rows) and n > 1, "ticks")
    for i, row in enumerate(rows):
        require(isinstance(row, dict) and type(row.get("tick")) is int and row["tick"] == i, i)

    def track(name, a, b):
        require(isinstance(name, str) and name.strip() and name != "tick", name)
        values = []
        for i in range(a, b+1):
            try:
                values.append(number(rows[i].get(name)))
            except ValueError as exc:
                raise ValueError(f"Missing or invalid {name} at tick {i}") from exc
        return values

    results, issues = [], []
    for kind, width in WIDTHS.items():
        require(isinstance(plan[kind], list), kind)
        for item in plan[kind]:
            require(isinstance(item, list) and len(item) == width, item)
            blink = kind == "blinks"
            a, b = item[2:4] if blink else item[1:3]
            require(type(a) is int and type(b) is int and 0 <= a <= b < n, item)
            x = track(item[0], a, b)
            changes = [abs(r-l) for l, r in zip(x, x[1:])]
            peak = max(changes, default=0)
            result = dict(kind=kind, channel=item[0], first=a, last=b, low=min(x), high=max(x),
                          peak=peak, peak_tick=a+1+changes.index(peak) if changes else None)
            if kind == "moves":
                travel, step, minimum = map(number, item[3:])
                require(abs(travel) > EPS and step > 0 and type(minimum) is int
                        and 2 <= minimum <= b-a, item)
                delta = x[-1] - x[0]
                count = sum(v > EPS for v in changes)
                ok = (delta * (1 if travel > 0 else -1) >= abs(travel)-EPS
                      and count >= minimum and peak <= step+EPS)
                result.update(delta=delta, moving=count)
            elif blink:
                ink = track(item[1], a, b)
                step = number(item[4])
                require(step > 0 and b-a >= 4, item)
                shut = [j for j, v in enumerate(x) if v <= .02]
                ok = bool(shut and min(x) >= 0 and max(x) <= 1 and min(ink) >= 0
                          and min(x[0], x[-1]) >= .9 and peak <= step+EPS
                          and shut[-1]-shut[0]+1 == len(shut)
                          and any(.02 < v < .9 for v in x[:shut[0]])
                          and any(.02 < v < .9 for v in x[shut[-1]+1:])
                          and all(ink[j] == 0 for j in shut)
                          and all(pixel > 0 for v, pixel in zip(x, ink) if v >= .9))
                result.update(closed=[a+j for j in shut])
            else:
                lo, hi = map(number, item[3:])
                require(lo <= hi, item)
                ok = lo-EPS <= min(x) and max(x) <= hi+EPS
            results.append(result)
            if not ok:
                issues.append(item)
    require(results, "empty plan")
    return dict(ticks=n, measurements=results, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("rows", type=Path)
    args = parser.parse_args()
    try:
        report = assess(*(json.loads(p.read_text(encoding="utf-8-sig")) for p in (args.plan, args.rows)))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
