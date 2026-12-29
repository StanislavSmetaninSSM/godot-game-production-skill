"""Check visible iris proportions and the choice of profile drawings on a 2D turn."""
import argparse
import json
from pathlib import Path

from eye_readability_2d import SIDES, intervals, number, point, require


def aspect(size):
    """Use visible pigment bounds measured along the axes of the head."""
    w, h = point(size, "iris bounds")
    require(w > 0 and h > 0 and w / h < 1e6, "iris dimensions")
    return w / h


def assess(plan, rows):
    """Compare independent per-pose references with a full renderer trace."""
    require(isinstance(plan, dict) and isinstance(rows, list), "plan or rows")
    n = plan.get("ticks")
    require(type(n) is int and len(rows) == n and n > 1, "ticks")
    profile = set().union(*intervals(plan.get("profile"), n, "profile"))
    limit = number(plan.get("tolerance"), "tolerance")
    require(0 < limit < 1, "tolerance")
    marks = plan.get("marks")
    require(isinstance(marks, dict) and marks, "marks")
    require(set(marks) <= {str(t) for t in range(n)}, "mark index")
    require({int(k) in profile for k in marks} == {True, False}, "both angles required")
    issues, scores = [], {}
    for t, row in enumerate(rows):
        require(isinstance(row, dict) and type(row.get("tick")) is int
                and row["tick"] == t, "tick order")
        side_view = t in profile
        require(row.get("sheet") in ("profile", "pair"), "sheet")
        if (row["sheet"] == "profile") != side_view:
            issues.append(dict(tick=t, rule="sheet"))
        reference = marks.get(str(t), {})
        if str(t) in marks:
            require(isinstance(reference, dict) and
                    set(reference) == ({"near"} if side_view else set(SIDES)), "mark sides")
        for eye in SIDES:
            require(eye in row, "missing trace field")
            actual = aspect(row[eye]) if row[eye] is not None else None
            if side_view and eye == "far" and actual is not None:
                issues.append(dict(tick=t, rule="far_visible"))
            if eye not in reference:
                continue
            expected = aspect(reference[eye])
            if actual is None:
                issues.append(dict(tick=t, eye=eye, rule="missing"))
                continue
            error = abs(expected - actual)
            scores[f"{t}-{eye}"] = dict(reference=round(expected, 4),
                                       observed=round(actual, 4), error=round(error, 4))
            if error > limit + 1e-8:
                issues.append(dict(tick=t, eye=eye, rule="aspect"))
    return dict(ticks=n, measures=scores, issues=issues)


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