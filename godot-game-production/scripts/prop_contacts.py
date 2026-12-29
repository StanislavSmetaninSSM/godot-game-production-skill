"""Check one two-handed rack to sender to receiver to shelf trace."""
import argparse
import json
import math
from pathlib import Path


def scalar(v):
    if type(v) not in (int, float) or not math.isfinite(v):
        raise ValueError("expected finite number")
    return v


def inspect(plan, rows):
    n = plan["count"]
    if type(n) is not int or n < 2 or len(rows) != n:
        raise ValueError("missing observations")
    eps, step = (scalar(plan[k]) for k in ("tolerance","max_step"))
    if min(eps,step) <= 0:
        raise ValueError("invalid physical limits")

    def tick(t):
        if type(t) is not int or not 0 <= t < n:
            raise ValueError("invalid event tick")
        return t

    events = plan["events"]
    transitions = ["sender","receiver","shelf"]
    if [e[1] for e in events] != transitions or not events[0][0] < events[1][0] < events[2][0]:
        raise ValueError("expected three ordered ownership changes")
    expected = {tick(t):h for t,h in events}
    for key in ("abort","loss","recovery"):
        if not plan[key]:
            raise ValueError("missing trial "+key)
        for t in plan[key]:
            tick(t)
            if key != "recovery":
                if t in expected:
                    raise ValueError("two events on one tick")
                expected[t] = "cancel" if key == "abort" else key
    births = set(map(tick, plan["respawn"]))
    if len(births) != len(plan["loss"]) or births.intersection(expected):
        raise ValueError("schedule one replacement per loss")
    for lost, new, following in zip(sorted(plan["loss"]), sorted(births),
                                    sorted(plan["loss"])[1:]+[events[0][0]]):
        if any(lost < t < new for t in plan["abort"]):
            raise ValueError("cannot cancel an absent prop")
        if not 0 < lost < new < following:
            raise ValueError("run loss and replacement trials before pickup")
    if max(plan["abort"]) >= events[0][0]:
        raise ValueError("cancel the reach before pickup")
    trials = sorted([*plan["abort"], *plan["loss"], *births, events[0][0]])
    for a,b in zip(trials, trials[1:]):
        if a not in births and not any(a < t < b for t in plan["recovery"]):
            raise ValueError("missing recovery before the next trial")
    if not any(t > events[2][0] for t in plan["recovery"]):
        raise ValueError("missing final release")
    elbow_step = scalar(plan["max_elbow_step"])
    if elbow_step <= 0:
        raise ValueError("invalid elbow limit")
    start, end = map(tick,plan["door"])
    door_actor, door_hand = plan.get("door_hand", [0, 0])
    if any(type(i) is not int or i not in (0, 1) for i in (door_actor, door_hand)):
        raise ValueError("invalid actor or hand for the door")
    if start >= end:
        raise ValueError("missing door rotation")
    locks = [set(),set()]
    for a,b,i in plan["lock"]:
        if i not in (0,1) or tick(a) > tick(b):
            raise ValueError("invalid contact window")
        locks[i].update(range(a,b+1))
    for i in (0,1):
        if not set(range(events[i][0],events[i+1][0]+1)) <= locks[i]:
            raise ValueError("no continuous support schedule")
    issues = []
    owner, uid, prev = "rack", None, None
    retired = set()
    errors = []
    jumps = []
    openings = []
    anchor = base_lengths = previous_elbows = None
    peak_elbow = 0.
    prior_transfer = None

    def fail(t, rule):
        issues.append(dict(tick=t,rule=rule))

    for t,r in enumerate(rows):
        if tick(r["tick"]) != t:
            raise ValueError("tick order")
        event = expected.get(t,"")
        if r["event"] != event:
            fail(t,"event")
        if event in transitions:
            owner = event
        if event == "loss":
            if uid is not None:
                retired.add(uid)
            owner, uid, prev = "", None, None
        if type(r["uid"]) is not int or r["uid"] < 0 or type(r["copies"]) is not int:
            raise ValueError("invalid item identity")
        if t == 0 or t in births:
            if not r["uid"] or r["uid"] in retired:
                fail(t,"replacement")
            uid = r["uid"]
            owner = "rack"
            anchor = None
        if r["holder"] != owner or r["copies"] != int(bool(owner)) or r["uid"] != (uid or 0):
            fail(t,"authority")
        if len(r["pos"]) != (3 if r["uid"] else 0):
            fail(t,"pose")
        elif r["pos"]:
            pos = [scalar(v) for v in r["pos"]]
            if event in transitions:
                if prior_transfer is not None and math.dist(pos,prior_transfer) <= eps:
                    fail(t,"no carry")
                prior_transfer = pos
            if anchor is None:
                anchor = pos
            if owner == "rack" and math.dist(pos,anchor) > eps:
                fail(t,"moved before pickup")
            if event == "shelf":
                anchor = pos
            if owner == "shelf" and math.dist(pos,anchor) > eps:
                fail(t,"moved after release")
            if prev is not None:
                dist = math.dist(pos,prev)
                jumps.append(dist)
                if dist > step:
                    fail(t,"jump")
            prev = pos
        arms = r["arms"]
        if len(arms) != 4 or any(len(a) < 6 for a in arms):
            raise ValueError("expected four arm observations")
        elbows = []
        if base_lengths is None:
            base_lengths = [a[1:3] for a in arms]
        for i,arm in enumerate(arms):
            reach, upper, lower, x, y, z = map(scalar, arm[:6])
            if (min(reach,upper,lower) <= 0 or reach > upper + lower + eps
                    or reach < abs(upper - lower) - eps
                    or math.dist((upper,lower),base_lengths[i]) > eps):
                fail(t,"arm reach or stretch")
            elbows.append((x,y,z))
            if previous_elbows is not None:
                delta = math.dist(previous_elbows[i], elbows[-1])
                peak_elbow = max(peak_elbow,delta)
                if delta > elbow_step:
                    fail(t,"elbow jump")
        previous_elbows = elbows
        hinge, knob, angle = (scalar(r[k]) for k in ("hinge","knob","opening"))
        if min(hinge,knob) < 0 or hinge > eps:
            fail(t,"hinge")
        if angle < 0:
            fail(t,"negative opening")
        if start <= t <= end:
            errors.append(knob)
            if knob > eps or (openings and angle < openings[-1]-1e-5):
                fail(t,"door")
            openings.append(angle)
        for field in ("grip","curl"):
            if len(r[field]) != 2 or any(len(pair)!=2 for pair in r[field]):
                raise ValueError("expected two pairs of hands")
            for i,pair in enumerate(r[field]):
                for x in pair:
                    if scalar(x) < 0 or (field=="curl" and x > 1):
                        raise ValueError("invalid hand measurement")
                    if t in locks[i]:
                        if field=="grip":
                            errors.append(x)
                            if not owner or x > eps: fail(t,"contact")
                        elif x < .9:
                            fail(t,"release")
        if start <= t <= end and r["curl"][door_actor][door_hand] < .9:
            fail(t,"door grip")
        if t in plan["recovery"] and (r["resting"] is not True or max(map(max,r["curl"])) > .1):
            fail(t,"recovery")
    if openings[-1]-openings[0] < 1.3:
        fail(end,"angle")
    return dict(frames=n, issues=issues, peak_error=max(errors), peak_elbow=peak_elbow, peak_step=max(jumps,default=0.))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path)
    parser.add_argument("trace",type=Path)
    args = parser.parse_args()
    try:
        report = inspect(*(json.loads(f.read_text(encoding="utf-8-sig")) for f in (args.plan,args.trace)))
    except (OSError,KeyError,TypeError,IndexError,ValueError) as e:
        parser.error(str(e))
    print(json.dumps(report,indent=2,allow_nan=False))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
