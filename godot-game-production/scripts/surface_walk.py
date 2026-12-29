"""Check a measured walk against a planned braking, seam and lift course."""
import argparse
import json
import math
from pathlib import Path


def number(x):
    if type(x) not in (float, int) or not math.isfinite(x):
        raise ValueError("expected finite measurement")
    return x


def validate(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("no trace")
    for t, row in enumerate(rows):
        if type(row["tick"]) is not int or row["tick"] != t:
            raise ValueError(f"missing or unordered tick {t}")
        if not isinstance(row["kind"], str) or not row["kind"]:
            raise ValueError("missing surface")
        for key in ("x", "floor", "speed", "hip", "platform"):
            number(row[key])
        for key in ("slide", "lean", "spread", "stride"):
            if key in row:
                number(row[key])
        if len(row["feet"]) != 2:
            raise ValueError("expected two feet")
        for foot in row["feet"]:
            if type(foot["lock"]) is not bool:
                raise ValueError("missing lock state")
            if type(foot.get("pivot", False)) is not bool or (foot.get("pivot") and not foot["lock"]):
                raise ValueError("invalid toe pivot")
            if "flex" in foot:
                number(foot["flex"])
            if "seat" in foot:
                if len(foot["seat"]) != 3:
                    raise ValueError("expected transverse offset, overlap and front layer difference")
                for n in foot["seat"]:
                    number(n)
            for marker in ("heel", "toe"):
                if len(foot[marker]) != 4:
                    raise ValueError("need x,y,z and signed clearance")
                for x in foot[marker]:
                    number(x)


def compare_rates(reference, alternate, tolerance):
    """Report the first divergent physics tick, including lock and surface changes."""
    validate(reference)
    validate(alternate)
    if number(tolerance) < 0:
        raise ValueError("negative tolerance")

    def same(a, b):
        if type(a) in (float, int) and type(b) in (float, int):
            return abs(number(a)-number(b)) <= tolerance
        if type(a) is not type(b):
            return False
        if isinstance(a, dict):
            return a.keys() == b.keys() and all(same(v, b[k]) for k, v in a.items())
        if isinstance(a, list):
            return len(a) == len(b) and all(same(u, v) for u, v in zip(a, b))
        return a == b

    if len(reference) != len(alternate):
        return [{"rule": "count", "tick": min(len(reference), len(alternate))}]
    for i, (a, b) in enumerate(zip(reference, alternate)):
        if not same(a, b):
            return [{"rule": "cadence", "tick": i}]
    return []


def inspect(plan, rows):
    validate(rows)
    hz = number(plan["hz"])
    eps = number(plan["tolerance"])
    if hz <= 0 or eps <= 0 or len(rows) != plan["count"]:
        raise ValueError("check units, rate and trace length")
    boot = plan.get("boot")
    if boot is not None:
        lateral, low, high = map(number, boot)
        if not (0 < low < high and lateral > 0):
            raise ValueError("invalid boot fit limits")
    elif any("seat" in f for row in rows for f in row["feet"]):
        raise ValueError("declare boot limits for measured cuffs")
    issues = []
    stops = []
    skid = [0.] * len(rows)
    lift_start, lift_end, rise = plan["lift"]
    if not plan["stops"] or not plan["seams"] or number(rise) == 0:
        raise ValueError("incomplete course")

    if "skid" in plan and plan["skid"] not in {s[0] for s in plan["stops"]}:
        raise ValueError("planned sliding material has no braking trial")

    def span(a, b):
        if not (type(a) is type(b) is int and 0 <= a < b < len(rows)):
            raise ValueError("invalid tick range")

    def fail(rule, t, marker=""):
        issues.append(dict(rule=rule, tick=t, marker=marker))

    previous = -1
    for kind, start, end, entry, accel in plan["stops"]:
        span(start, end)
        if (number(entry) <= 0 or number(accel) <= 0 or start <= previous
                or abs((end-start)/hz-entry/accel) > 1e-6):
            raise ValueError("invalid braking trial")
        previous = end
        origin = rows[start]["x"]
        for t in range(start, end+1):
            u = (t-start)/hz
            distance = entry*u-accel*u*u/2
            row = rows[t]
            if (row["kind"] != kind or abs(row["speed"]-entry+accel*u) > eps
                    or abs(row["x"]-origin-distance) > eps):
                fail("braking", t, kind)
            if kind == plan.get("skid"):
                skid[t] += distance
                if not all(f["lock"] and not f.get("pivot") for f in row["feet"]):
                    fail("skid", t)
        if kind == plan.get("skid"):
            for t in range(end+1, len(rows)):
                skid[t] += entry**2/(2*accel)
        stops.append(dict(kind=kind, entry=rows[start]["speed"],
                          seconds=(end-start)/hz, metres=rows[end]["x"]-origin))
    for t, left, right in plan["seams"]:
        span(t, t+1)
        a, b = rows[t:t+2]
        if (a["kind"] != left or b["kind"] != right
                or abs(b["x"]-a["x"]-(a["speed"]+b["speed"])/(2*hz)) > eps
                or abs(b["speed"]-a["speed"]) > eps
                or abs(b["floor"]-a["floor"]) > eps
                or abs((b["hip"]-a["hip"])-(b["floor"]-a["floor"])) > 2*eps):
            fail("seam", t)
    span(lift_start, lift_end)
    if abs(rows[lift_end]["hip"]-rows[lift_start]["hip"]-rise) > 2*eps:
        fail("platform", lift_end, "hip")
    max_drift = max_lock_error = penetration = 0.
    anchors = {}
    for t, row in enumerate(rows):
        dy = row["platform"]-rows[0]["platform"]
        if t <= lift_start or t >= lift_end:
            if abs(dy-(0 if t <= lift_start else rise)) > eps:
                fail("platform", t)
        if lift_start <= t <= lift_end:
            if (abs(row["floor"]-rows[lift_start]["floor"]-dy) > eps
                    or abs(row["x"]-rows[lift_start]["x"]) > eps or abs(row["speed"]) > eps
                    or row["kind"] != rows[lift_start]["kind"]
                    or not all(f["lock"] and not f.get("pivot") for f in row["feet"])
                    or (t > lift_start and (row["platform"]-rows[t-1]["platform"])*rise < -1e-8)):
                fail("platform", t)
        if not any(f["lock"] for f in row["feet"]):
            fail("air", t)
        if abs(row.get("slide", 0)-skid[t]) > eps:
            fail("slide", t)
        for i, foot in enumerate(row["feet"]):
            if boot is not None:
                if "seat" not in foot:
                    raise ValueError(f"missing boot measurement at tick {t}")
                offset, burial, front = foot["seat"]
                if abs(offset) > lateral or not low <= burial <= high or front <= 0:
                    fail("boot", t, str(i))
            for marker in ("heel", "toe"):
                pinned = foot["lock"] and not (marker == "heel" and foot.get("pivot"))
                label = f"{i}.{marker}"
                x, y, z, clearance = foot[marker]
                penetration = max(penetration, -clearance)
                if clearance < -eps or (pinned and clearance > eps):
                    fail("clearance", t, label)
                if not pinned:
                    anchors.pop(label, None)
                    continue
                max_lock_error = max(max_lock_error, abs(clearance))
                pos = (x-skid[t], y-dy, z)
                drift = math.dist(anchors.setdefault(label, pos), pos)
                max_drift = max(max_drift, drift)
                if drift > eps:
                    fail("drift", t, label)
    return dict(count=len(rows), issues=issues, stops=stops, max_drift=max_drift,
                max_lock_error=max_lock_error, penetration=penetration)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--compare", type=Path, nargs="+")
    args = parser.parse_args()

    def read(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))

    try:
        plan = read(args.plan)
        reference = read(args.trace)
        result = inspect(plan, reference)
        for other in args.compare or []:
            alternate = read(other)
            differences = compare_rates(reference, alternate, 1e-5)
            # A sub-tolerance difference can still cross an absolute limit.
            failures = differences or inspect(plan, alternate)["issues"]
            result["issues"].extend(dict(issue, trace=str(other)) for issue in failures)
    except (OSError, KeyError, ValueError, TypeError, IndexError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
