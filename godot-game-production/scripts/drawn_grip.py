"""Audit projected shoulder, elbow, wrist and grip markers from a finished 2D rig."""
import argparse
import json
import math
from pathlib import Path


def finite(x):
    if type(x) not in (int, float) or not math.isfinite(x):
        raise ValueError("expected a finite number")
    return x


def unit(x):
    if not 0 <= finite(x) <= 1:
        raise ValueError("expected a normalized value")
    return x


def turn(arm):
    """Unsigned change of direction on screen, not an anatomical joint angle."""
    _, _, x, y, u, v, p, q = arm
    a, b, c, d = u-x, v-y, p-u, q-v
    if math.hypot(c,d) < 1e-6 or math.hypot(a,b) < 1e-6:
        raise ValueError("coincident projected markers")
    return math.degrees(abs(math.atan2(a*d-b*c, a*c+b*d)))


def inspect(plan, rows):
    n = plan["count"]
    names = plan["hands"]
    if (type(n) is not int or n < 2 or len(rows) != n or not isinstance(names,list)
            or not names or not all(type(x) is str and x for x in names)):
        raise ValueError("missing frames or views")
    for name in ("max_step", "min_forearm", "max_turn", "max_pair_step", "socket_tolerance"):
        if finite(plan[name]) <= 0:
            raise ValueError("invalid limit")
    if plan["max_turn"] >= 180 or plan["max_pair_step"] > 1:
        raise ValueError("invalid angle or weight limit")
    holds = {}
    for start, stop, hand, kind in plan["holds"]:
        if (any(type(v) is not int for v in (start,stop,hand))
                or not 0 <= start <= stop < n or not 0 <= hand < len(names)
                or type(kind) is not str or not kind):
            raise ValueError("invalid hold")
        for t in range(start,stop+1):
            if (t,hand) in holds:
                raise ValueError("overlapping holds")
            holds[t,hand] = kind
    if not holds:
        raise ValueError("no contact windows")

    issues = []
    stats = [dict(max_turn=0., max_hold_turn=0., max_step=0., held=0) for _ in names]
    for t,row in enumerate(rows):
        if type(row["tick"]) is not int or t != row["tick"] or len(row["drawn"]) != len(names):
            raise ValueError("non-contiguous ticks or missing hand")
        for i,hand in enumerate(row["drawn"]):
            def fail(rule):
                issues.append(dict(tick=t,hand=i,rule=rule))
            s = stats[i]
            arm = [finite(x) for x in hand["arm"]]
            if len(arm) != 8:
                raise ValueError("need four XY markers")
            if math.dist(arm[2:4],arm[4:6]) < plan["min_forearm"]:
                fail("collapsed forearm")
            angle = turn(arm)
            s["max_turn"] = max(angle,s["max_turn"])
            if angle > plan["max_turn"]:
                fail("wrist reversal")
            if hand["art"] != names[i]:
                fail("wrong view")
            back, prop, front = map(finite, hand["layers"])
            if finite(hand["miss"]) < 0:
                raise ValueError("negative distance")
            if (t,i) in holds:
                s["held"] += 1
                s["max_hold_turn"] = max(angle,s["max_hold_turn"])
                if not back < prop < front:
                    fail("flat grip")
                if hand["grip"] != holds[t,i]:
                    fail("wrong contact")
                if hand["miss"] > plan["socket_tolerance"]:
                    fail("socket miss")
                if hand["seated"] is not True:
                    fail("unseated")
                if hand["closed"] < .9:
                    fail("open hand")
            if t:
                prior = rows[t-1]["drawn"][i]
                delta = max(math.dist(arm[k:k+2],prior["arm"][k:k+2]) for k in (0,2,4,6))
                s["max_step"] = max(delta,s["max_step"])
                if delta > plan["max_step"]:
                    fail("marker jump")
            for key, reason in (("exposed","drawing jump"), ("ink","seam jump"),
                                ("folds","fold jump"), ("closed","finger jump")):
                weight = unit(hand[key])
                if t and abs(weight - prior[key]) > plan["max_pair_step"]:
                    fail(reason)
    return dict(frames=n, stats=stats, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path)
    parser.add_argument("trace",type=Path)
    args = parser.parse_args()
    try:
        report = inspect(*(json.loads(p.read_text(encoding="utf-8-sig"))
                           for p in (args.plan,args.trace)))
    except (OSError,ValueError,TypeError,KeyError,IndexError) as e:
        parser.error(str(e))
    print(json.dumps(report,indent=2,allow_nan=False))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
