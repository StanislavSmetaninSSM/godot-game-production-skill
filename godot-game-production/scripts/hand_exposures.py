"""Check registered, isolated hand silhouettes in an RGBA8 strip from a game."""
import argparse
import json
import math
from pathlib import Path

ALPHA = bytes([0]*128+[1]*128)


def _integer(x, minimum):
    if type(x) is not int or x < minimum:
        raise ValueError("invalid index or dimension")
    return x


def _ratio(x):
    if type(x) not in (float, int) or not math.isfinite(x) or not 0 < x <= 1:
        raise ValueError("expected a finite fraction in (0,1]")
    return x


def inspect(plan, stream):
    """Read one tightly packed frame per tick. Each hand has one fixed-size cell."""
    if set(plan) != {"width","height","count","hands","spans","max_change"}:
        raise ValueError("unexpected or missing plan keys")
    w, h = (_integer(plan[k], 3) for k in ("width", "height"))
    count = _integer(plan["count"], 2)
    names = plan["hands"]
    if (type(names) is not list or not names or
            not all(type(n) is str and n.strip() for n in names) or len(set(names)) != len(names)):
        raise ValueError("supply unique hand names")
    n = len(names)
    limit = _ratio(plan["max_change"])
    spans = []
    if not isinstance(plan["spans"], list):
        raise ValueError("expected spans")
    for a,b,i,minimum,moves in plan["spans"]:
        for x in (a,b,i):
            _integer(x,0)
        if i>=n or not a<b<count or _integer(moves,1)>b-a:
            raise ValueError("invalid motion window")
        spans.append(dict(first=a,last=b,hand=i,minimum=_ratio(minimum),required=moves,changes=0))
    if {s["hand"] for s in spans} != set(range(n)):
        raise ValueError("every hand needs an active interval")

    def change(x,y):
        return (x ^ y).bit_count() / (x | y).bit_count()

    # One bit per alpha byte. Accumulate relative to a span's opening silhouette.
    border = int.from_bytes(bytes([1]*w+([1]+[0]*(w-2)+[1])*(h-2)+[1]*w),"little")
    issues, previous = [], [None]*n
    peaks = [dict(hand=name,peak=0.,tick=None,pops=0) for name in names]
    stride = n*w
    for t in range(count):
        raw = stream.read(stride*h*4)
        if len(raw) != stride*h*4:
            raise ValueError(f"incomplete frame {t}")
        alpha = raw[3::4].translate(ALPHA)
        for i in range(n):
            mask = int.from_bytes(b"".join(alpha[pos:pos+w] for pos in
                                           range(i*w, stride*h, stride)), "little")
            if not mask:
                raise ValueError(f"empty hand {i} at tick {t}")
            if mask & border:
                issues.append(dict(rule="clipped",tick=t,hand=i))
            delta = change(previous[i],mask) if t else 0.
            if delta > peaks[i]["peak"]:
                peaks[i].update(peak=delta,tick=t)
            if delta > limit:
                peaks[i]["pops"] += 1
                issues.append(dict(rule="pop",tick=t,hand=i,value=delta))
            for s in spans:
                if s["hand"] != i or not s["first"] <= t <= s["last"]:
                    continue
                if t == s["first"]:
                    s["initial"] = mask
                    continue
                if delta >= .003:
                    s["changes"] += 1
                if t == s["last"]:
                    s["travel"] = change(s.pop("initial"),mask)
                    if s["changes"] < s["required"]:
                        issues.append(dict(rule="frozen",tick=t,hand=i))
                    if s["travel"] < s["minimum"]:
                        issues.append(dict(rule="short motion",tick=t,hand=i))
            previous[i] = mask
    if stream.read(1):
        raise ValueError("trailing data")
    return dict(frames=count,peaks=peaks,spans=spans,issues=issues)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan",type=Path)
    cli.add_argument("rgba",type=Path)
    args=cli.parse_args()
    try:
        with args.rgba.open("rb") as source:
            result=inspect(json.loads(args.plan.read_text(encoding="utf-8-sig")),source)
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        cli.error(str(exc))
    print(json.dumps(result,indent=2,allow_nan=False))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
