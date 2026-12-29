"""Check an ordered destruction trial against an independently authored plan."""

import argparse
import json
from math import isfinite
from pathlib import Path

PHASES = ("blocked", "weak", "away", "glance", "break", "same", "repeat", "cross", "neighbor", "settled")


def number(value):
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def inspect(plan, data):
    """Return violations. The nominal trial includes debris for every target."""
    objects, cap, ticks = (plan.get(k) for k in ("objects", "cap", "ticks"))
    if (not isinstance(objects, dict) or not objects or
            any(not isinstance(k, str) or not k or not number(v) or v <= 0 for k, v in objects.items()) or
            any(type(n) is not int or n <= 0 for n in (cap, ticks))):
        raise ValueError("specify positive thresholds, cap and ticks")
    rows, active = data.get("events"), data.get("active")
    issues = []
    if not isinstance(active, list) or len(active) != ticks or any(
            type(x) is not int or not 0 <= x <= cap for x in active):
        return {"issues": ["missing, malformed or over-budget physics samples"]}
    if active[-1] or active[0]:
        issues.append("pieces alive at start or after cleanup")
    if not isinstance(rows, list) or any(
            not isinstance(r, dict) or not isinstance(r.get("id"), str) or r["id"] not in objects for r in rows):
        return {"issues": issues + ["missing events or unknown object"]}
    windows = []
    for key, threshold in objects.items():
        group = [r for r in rows if r["id"] == key]
        if [r.get("event") for r in group] != list(PHASES):
            issues.append(f"{key}: missing, repeated or reordered observations")
            continue
        prev = -1
        for i, row in enumerate(group):
            event = PHASES[i]
            t, j, count = (row.get(k) for k in ("tick", "normal", "hits"))
            if (type(t) is not int or not 0 <= t < ticks or
                    (t != prev if event == "same" else t <= prev)):
                issues.append(f"{key}/{event}: wrong physics tick")
                continue
            prev = t
            if type(count) is not int or count != int(i >= 4):
                issues.append(f"{key}/{event}: wrong cumulative rewards")
            if type(row.get("blocked")) is not bool or (
                    event not in ("break", "same") and row["blocked"] != (i < 4 or event == "neighbor")):
                issues.append(f"{key}/{event}: collision mismatch")
            if not number(j) or not (0 < j < threshold if event == "weak" else
                                     j < 0 if event == "away" else
                                     j >= threshold if event in ("break", "same", "repeat") else j == 0):
                issues.append(f"{key}/{event}: wrong normal impulse")
            if event == "break":
                windows.append([t, ticks])
            if event == "settled" and windows:
                windows[-1][1] = t
            if event == "break" and not active[t]:
                issues.append(f"{key}: no fragments on impact")
            if event == "settled" and active[t]:
                issues.append(f"{key}: uncleared debris")
    end = -1
    for a, b in sorted(windows):
        if a <= end:
            issues.append("overlapping destruction windows in a sequential trial")
        if any(active[t] > active[t-1] for t in range(a+1, b+1) if t < ticks):
            issues.append("new fragments after the initial impact")
        end = b
    if any(x and not any(a <= t < b for a, b in windows) for t, x in enumerate(active)):
        issues.append("fragments outside a destruction window")
    return {"peak": max(active), "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    result = inspect(*(json.loads(p.read_text(encoding="utf-8")) for p in (args.plan, args.log)))
    print(json.dumps(result, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
