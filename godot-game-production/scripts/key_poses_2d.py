"""Compare planned key drawings, support marks and a prop contact with a draw log."""
import argparse
import json
import math
from pathlib import Path


def require(condition, field):
    if not condition:
        raise ValueError(f"Invalid or missing {field}")


def name(value):
    return isinstance(value, str) and bool(value.strip())


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def point(value):
    return isinstance(value, list) and len(value) == 2 and all(map(number, value))


def assess(plan, rows):
    require(isinstance(plan, dict) and isinstance(rows, list) and rows, "plan or rows")
    require(type(plan.get("fps")) is int and plan["fps"] > 0, "fps")
    limit = plan.get("tolerance_px")
    require(number(limit) and limit >= 0, "tolerance_px")
    marks, poses = plan.get("marks"), plan.get("poses")
    require(isinstance(marks, dict) and all(name(k) and point(v) for k, v in marks.items()), "marks")
    require(isinstance(poses, list) and poses, "poses")
    total = 0
    for p in poses:
        require(isinstance(p, dict) and name(p.get("drawing")), "drawing")
        require(type(p.get("ticks")) is int and p["ticks"] > 0, "ticks")
        require("support" in p and (p["support"] is None or
                (name(p["support"]) and p["support"] in marks)), "planned support")
        total += p["ticks"]
    require(len({p["drawing"] for p in poses}) >= 2, "distinct drawing IDs")
    contact = plan.get("contact")
    if "contact" in plan:
        require(isinstance(contact, list) and len(contact) == 4, "contact")
        before, first, last, after = contact
        require(type(first) is int and type(last) is int and 0 <= first <= last < total,
                "contact order")
        require((before is None and first == 0) or
                (type(before) is int and 0 <= before < first), "approach")
        require((after is None and last == total - 1) or
                (type(after) is int and last < after < total), "release")

    issues = []
    peak = gap = jump = 0.0
    held = slot = 0
    if len(rows) != total:
        issues.append(f"expected {total} draws, received {len(rows)}")
    end = poses[0]["ticks"]
    for i, row in enumerate(rows):
        require(isinstance(row, dict) and type(row.get("tick")) is int, f"tick at {i}")
        require(name(row.get("drawing")), f"drawing at {i}")
        require("support" in row and "point" in row and (
            (row["support"] is None and row["point"] is None) or
            (name(row["support"]) and point(row["point"]))), f"support at {i}")
        if i >= total:
            continue
        if i == end:
            slot += 1
            end += poses[slot]["ticks"]
        p = poses[slot]
        if row["tick"] != i:
            issues.append(f"{i} tick")
        if row["drawing"] != p["drawing"]:
            issues.append(f"{i} drawing")
        if row["support"] != p["support"]:
            issues.append(f"{i} support")
        elif p["support"] is not None:
            error = math.dist(row["point"], marks[p["support"]])
            peak = max(peak, error)
            if error > limit:
                issues.append(f"{i} support position")
            if i and rows[i-1]["support"] == p["support"]:
                step = math.dist(row["point"], rows[i-1]["point"])
                jump = max(jump, step)
                if step > limit:
                    issues.append(f"{i} support jump")
        if contact and (i in (before, after) or first <= i <= last):
            require(point(row.get("palm")) and point(row.get("object")), f"contact at {i}")
            distance = math.dist(row["palm"], row["object"])
            if i in (before, after):
                if distance <= limit:
                    issues.append(f"{i} expected separation")
            else:
                gap = max(gap, distance)
                held += 1
                if distance > limit:
                    issues.append(f"{i} lost contact")
    return dict(ticks=len(rows), target_fps=plan["fps"], exposures=len(poses),
                drawing_ids=len({r["drawing"] for r in rows}), held_ticks=held,
                max_mark_error_px=peak, max_step_px=jump,
                max_contact_error_px=gap if held else None, issues=issues)


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "duplicate key")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("rows", type=Path)
    args = parser.parse_args()
    try:
        result = assess(*(json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
                          for p in (args.plan, args.rows)))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
