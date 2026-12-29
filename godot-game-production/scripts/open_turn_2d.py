"""Audit both directions of a fully open single-eye to two-eye head turn."""
import argparse
import json
import math
from pathlib import Path

from eye_readability_2d import number, point, require


def assess(plan, rows):
    """Both windows use inclusive ticks. Far area is the visible aperture in close pixels."""
    require(isinstance(plan, dict) and isinstance(rows, list), "plan or trace")
    ticks = plan.get("ticks")
    turns = plan.get("turns")
    require(type(ticks) is int and ticks > 0 and isinstance(turns, list), "ticks or turns")
    for k in ("min_height", "max_travel", "max_step", "max_drift"):
        require(number(plan.get(k), k) > 0, k)
    require(plan["max_drift"] < plan["max_step"] < 1, "area limits")
    for k in ("min_core", "min_partials"):
        require(type(plan.get(k)) is int and plan[k] > 0, k)
    expected = []
    end = -1
    directions = set()
    for turn in turns:
        require(isinstance(turn, list) and len(turn) == 3, "window")
        a, b, direction = turn
        require(type(a) is int and type(b) is int and end < a < b < ticks, "window range")
        require(b-a-1 >= plan["min_partials"] and direction in ("reveal", "hide"), "window size")
        expected.extend(range(a, b+1))
        directions.add(direction)
        end = b
    require(directions == {"reveal", "hide"} and len(rows) == len(expected), "coverage")
    data = {}
    issues, metrics = [], []
    for i, row in zip(expected, rows):
        require(isinstance(row, dict) and type(row.get("tick")) is int and row["tick"] == i, "tick")
        data[i] = row
        lids = point(row.get("lids"), "lid values")
        require(all(0 <= v <= 1 for v in lids), "lid range")
        if min(lids) < 1:
            issues.append(dict(tick=i, rule="blink"))
        point(row.get("center"), "near pupil")
        require(number(row.get("height"), "near opening") >= 0, "height")
        for k in ("near_core", "far_core", "far_area"):
            require(type(row.get(k)) is int and row[k] >= 0, k)
        if row["height"] < plan["min_height"]:
            issues.append(dict(tick=i, rule="aperture"))
        if row["near_core"] < plan["min_core"]:
            issues.append(dict(tick=i, rule="near"))
    for a, b, direction in turns:
        order = list(range(a,b+1)) if direction == "reveal" else list(range(b,a-1,-1))
        shown = data[order[-1]]["far_area"]
        if not shown:
            issues.append(dict(tick=order[-1], rule="missing"))
            continue
        if data[order[0]]["far_area"] or data[order[0]]["far_core"]:
            issues.append(dict(tick=order[0], rule="residue"))
        steps, travel, partials = [], [], 0
        prev = data[order[0]]
        for i in order[1:]:
            row = data[i]
            v = row["far_area"]/shown
            delta = v - prev["far_area"]/shown
            distance = math.dist(row["center"], prev["center"])
            steps.append(delta)
            travel.append(distance)
            if .08 <= v <= .92:
                partials += 1
            if delta > plan["max_step"] + 1e-8:
                issues.append(dict(tick=i, rule="cut"))
            if delta < -plan["max_drift"] - 1e-8:
                issues.append(dict(tick=i, rule="reverse"))
            if v >= .9 and row["far_core"] < plan["min_core"]:
                issues.append(dict(tick=i, rule="far"))
            if distance > plan["max_travel"] + 1e-8:
                issues.append(dict(tick=i, rule="travel"))
            prev = row
        if partials < plan["min_partials"]:
            issues.append(dict(tick=a, rule="partials"))
        metrics.append(dict(direction=direction, partials=partials, peak_step=max(steps),
                            peak_reversal=max(0.,-min(steps)), peak_travel=max(travel),
                            low_height=min(data[i]["height"] for i in order)))
    return dict(frames=len(rows), turns=metrics, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        result = assess(*(json.loads(p.read_text(encoding="utf-8-sig"))
                          for p in (args.plan, args.trace)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())