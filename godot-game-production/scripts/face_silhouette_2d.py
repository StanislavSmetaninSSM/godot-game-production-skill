"""Check nose and jaw ray distances against a prior take or two registered drawings."""
import argparse
import json
from pathlib import Path

from eye_readability_2d import number, require


def assess(plan, before, after):
    """Compare every adjacent pair on each ray, including the return and held ends."""
    return _check(plan, before, after, False)


def assess_first(plan, frames):
    """Check an original turn against independent start and profile measurements."""
    return _check(plan, None, frames, True)


def _check(plan, before, after, first):
    require(isinstance(plan, dict), "plan")
    ticks, passes, zones = (plan.get(k) for k in ("ticks", "passes", "zones"))
    require(type(ticks) is int and ticks >= 6 and isinstance(passes, list) and len(passes)==2, "passes")
    require(isinstance(zones, dict) and set(zones)=={"nose","jaw"}, "zones")
    if first:
        require("ratio" not in plan, "unexpected ratio in first take")
    else:
        require(0 < number(plan.get("ratio"), "ratio") < 1, "ratio")
    for cfg in zones.values():
        require(isinstance(cfg, dict) and type(cfg.get("rays")) is int and cfg["rays"] >= 2, "rays")
        for name in ("step", "min_travel"):
            require(number(cfg.get(name), name) > 0, name)
        if first:
            require(number(cfg.get("tolerance"), "tolerance") > 0, "tolerance")
            for name in ("start","end"):
                target = cfg.get(name)
                require(isinstance(target,list) and len(target)==cfg["rays"], "target length")
                require(all(number(v,name)>=0 for v in target), name)
    spans = {}
    end = -1
    for entry in passes:
        require(isinstance(entry, list) and len(entry)==3, "arc")
        a, b, label = entry
        require(type(a) is int and type(b) is int and end < a <= b-2 and b < ticks
                and label in ("out", "back") and label not in spans, "order")
        spans[label] = range(a,b+1)
        end = b

    def index(rows):
        require(isinstance(rows,list) and len(rows)==sum(map(len,spans.values())), "coverage")
        frames = {}
        for t, row in zip((t for seq in spans.values() for t in seq), rows):
            require(isinstance(row,dict) and type(row.get("tick")) is int and row["tick"]==t, "tick")
            for part, cfg in zones.items():
                ray = row.get(part)
                require(isinstance(ray,list) and len(ray)==cfg["rays"], part)
                require(all(number(r,part) >= 0 for r in ray), "negative radius")
            frames[t] = row
        return frames

    old = None if first else index(before)
    new = index(after)
    results, issues = [], []
    for direction, seq in spans.items():
        for part, cfg in zones.items():
            def peak(frames):
                return max((abs(frames[t][part][j]-frames[t-1][part][j]),t,j)
                           for t in seq[1:] for j in range(cfg["rays"]))
            jump, tick, ray = peak(new)
            travel = max(max(col)-min(col) for col in zip(*(new[t][part] for t in seq)))
            result = dict(direction=direction, zone=part, after=jump, tick=tick, ray=ray, travel=travel)
            checks = [("step",jump>cfg["step"]), ("travel",travel<cfg["min_travel"])]
            if first:
                endpoints = (seq[0],seq[-1]) if direction=="out" else (seq[-1],seq[0])
                error = max(abs(a-b) for t,k in zip(endpoints,("start","end"))
                            for a,b in zip(new[t][part],cfg[k]))
                result["endpoint_error"] = error
                checks.append(("endpoints",error>cfg["tolerance"]))
            else:
                prev, was, _ = peak(old)
                result.update(before=prev, old_tick=was)
                checks.append(("ratio",prev<=0 or jump>plan["ratio"]*prev))
            results.append(result)
            for rule, fail in checks:
                if fail:
                    issues.append(dict(direction=direction, zone=part, rule=rule))
    return dict(results=results, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", action="store_true", help="use drawing landmarks, omit before.json")
    parser.add_argument("plan",type=Path)
    parser.add_argument("traces",nargs="+",type=Path)
    args = parser.parse_args()
    if len(args.traces) != (1 if args.first else 2):
        parser.error("expected one trace with --first, otherwise two")
    try:
        check = assess_first if args.first else assess
        result = check(*(json.loads(p.read_text(encoding="utf-8-sig"))
                         for p in [args.plan]+args.traces))
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result,indent=2,allow_nan=False))
    return int(bool(result["issues"]))


if __name__=="__main__":
    raise SystemExit(main())
