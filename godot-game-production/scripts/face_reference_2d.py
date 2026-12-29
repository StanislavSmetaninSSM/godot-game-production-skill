"""Validate paired source, portrait and gameplay evidence for a drawn performance."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def require(condition, label):
    if not condition:
        raise ValueError(label)


def length(value, label):
    require(type(value) in (int, float) and 0 <= value < 1e12 and math.isfinite(value), label)
    return value


def digest(folder, name):
    require(isinstance(name, str) and name.strip(), "file name")
    path = folder / name
    require(path.is_file() and path.stat().st_size, f"missing evidence {name}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assess(plan, observations, folder):
    """Lengths are measured manually or from landmarks, in pixels of each view."""
    require(isinstance(plan, dict) and plan and isinstance(observations, dict)
            and plan.keys() == observations.keys(), "incomplete comparison")
    issues, comparisons = [], {}
    capture_ticks = {}
    for pose, source in plan.items():
        row = observations[pose]
        require(isinstance(pose, str) and pose.strip() and isinstance(source, dict)
                and isinstance(row, dict), "comparison")
        original = digest(folder, source.get("source"))
        require(original == source.get("sha256"), f"{pose} source changed")
        hashes = {view:digest(folder, row.get(view)) for view in ("portrait", "game")}
        require(len({original, *hashes.values()}) == 3, f"{pose} duplicate evidence")
        tick = row.get("tick")
        require(type(tick) is int and type(source.get("tick")) is int
                and tick == source["tick"] >= 0, f"{pose} tick")
        pair = frozenset(hashes.values())
        require(capture_ticks.setdefault(pair, tick) == tick, f"{pose} reused capture pair")
        scale = length(source.get("scale"), pose)
        rendered = length(row.get("scale"), pose)
        require(min(scale, rendered) >= 1, f"{pose} scale")
        cues = source.get("cues")
        require(isinstance(cues, dict) and cues and isinstance(row.get("cues"), dict)
                and cues.keys() == row["cues"].keys(), f"{pose} cues")
        deltas = {}
        for cue, pair in cues.items():
            require(isinstance(pair, list) and len(pair) == 2, f"{pose} {cue}")
            ref, limit = [length(n, cue) for n in pair]
            require(limit < 1, f"{pose} tolerance")
            delta = length(row["cues"][cue], cue) / rendered - ref / scale
            deltas[cue] = delta
            if abs(delta) > limit + 1e-9:
                issues.append(dict(pose=pose, tick=tick, cue=cue, delta=delta))
        note = row.get("note")
        require(row.get("review") in ("match", "revise") and isinstance(note, str)
                and note.strip(), f"{pose} missing visual decision")
        if row["review"] != "match":
            issues.append(dict(pose=pose, tick=tick, cue="review"))
        comparisons[pose] = dict(tick=tick, source=original, captures=hashes,
                                 deltas=deltas, review=row["review"], note=note)
    return dict(comparisons=comparisons, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("observations", type=Path)
    args = parser.parse_args()
    try:
        result = assess(json.loads(args.plan.read_text(encoding="utf-8-sig")),
                        json.loads(args.observations.read_text(encoding="utf-8-sig")),
                        args.plan.parent)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
