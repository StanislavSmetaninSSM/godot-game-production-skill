"""Compare registered hair regions across both passes of a 2D head turn."""
import argparse
import json
from pathlib import Path

from eye_readability_2d import number, point, require


def assess(plan, before, after):
    """Use [changed fraction, mean absolute channel difference] per region and end tick."""
    require(isinstance(plan, dict), "plan")
    n = plan.get("ticks")
    passes, zones = plan.get("passes"), plan.get("zones")
    require(type(n) is int and n > 0 and isinstance(passes, list) and len(passes)==2, "passes")
    require(isinstance(zones, list) and zones and
            all(isinstance(z,str) and z.strip() and z!="tick" for z in zones) and
            len(set(zones))==len(zones), "zones")
    for key in ("min_motion", "max_change", "max_mean", "max_peak_ratio"):
        require(number(plan.get(key), key)>0, key)
    require(plan["min_motion"]<plan["max_change"]<1 and plan["max_mean"]<=255
            and plan["max_peak_ratio"]<1, "limits")
    end = -1
    spans = {}
    for arc in passes:
        require(isinstance(arc,list) and len(arc)==3, "pass")
        a,b,direction = arc
        require(type(a) is int and type(b) is int and end<=a<b<n and a>=0
                and direction in ("out","back") and direction not in spans, "arc")
        spans[direction] = range(a+1,b+1)
        end = b
    def index(rows):
        require(isinstance(rows,list) and len(rows)==sum(map(len,spans.values())), "coverage")
        data = {}
        for tick,row in zip((i for span in spans.values() for i in span), rows):
            require(isinstance(row,dict) and type(row.get("tick")) is int and row["tick"]==tick, "order")
            for z in zones:
                area,mean = point(row.get(z),z)
                require(0<=area<=1 and 0<=mean<=255, "measurement")
            data[tick] = row
        return data
    old, new = index(before), index(after)
    issues, results = [], []
    for direction,span in spans.items():
        for z in zones:
            prev = max(old[i][z][0] for i in span)
            peak = max(span,key=lambda i: new[i][z][0])
            area = new[peak][z][0]
            avg = max(new[i][z][1] for i in span)
            ratio = area/prev if prev else None
            results.append(dict(direction=direction,zone=z,tick=peak,before=prev,
                                after=area,ratio=ratio,peak_mean=avg))
            for rule,fail in (("static",area<plan["min_motion"]),
                              ("area",area>plan["max_change"]),
                              ("mean",avg>plan["max_mean"]),
                              ("ratio",ratio is None or ratio>plan["max_peak_ratio"])):
                if fail:
                    issues.append(dict(direction=direction,zone=z,rule=rule))
    return dict(results=results,issues=issues)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("plan","before","after"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    try:
        result=assess(*(json.loads(path.read_text(encoding="utf-8-sig"))
                        for path in (args.plan,args.before,args.after)))
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result,indent=2,allow_nan=False))
    return int(bool(result["issues"]))


if __name__=="__main__":
    raise SystemExit(main())