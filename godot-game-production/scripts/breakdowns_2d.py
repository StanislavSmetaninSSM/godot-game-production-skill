"""Check movement between adjacent 2D keys using body-local and stage landmarks."""
import argparse
import json
import math
from pathlib import Path


def require(test, label):
    if not test:
        raise ValueError(f"Invalid or missing {label}")


def number(v):
    return type(v) in (int, float) and math.isfinite(v)


def name(v):
    return isinstance(v, str) and bool(v.strip())


def below(x, limit):
    """Ignore floating-point roundoff from axis normalization at inclusive limits."""
    return x < limit and not math.isclose(x, limit, rel_tol=1e-12, abs_tol=1e-12)


def assess(plan, rows):
    require(isinstance(plan, dict) and isinstance(rows, list), "plan/rows")
    require(set(plan) <= {"ticks", "body", "size", "tolerance", "max_delta",
                          "spans", "plants", "steps", "contact"}, "plan keys")
    n = plan.get("ticks")
    require(type(n) is int and n >= 2 and len(rows) == n, "tick count")
    for i, row in enumerate(rows):
        require(isinstance(row, dict) and type(row.get("tick")) is int and row["tick"] == i,
                f"draw {i}")
    for key in ("tolerance", "size", "max_delta"):
        require(number(plan.get(key)) and plan[key] > 0, key)
    tolerance = plan["tolerance"]
    body = plan.get("body")
    require(isinstance(body, list) and len(body) == 2 and all(map(name, body))
            and body[0] != body[1], "body markers")

    def point(i, label):
        require(name(label), "landmark name")
        v = rows[i].get(label)
        require(isinstance(v, list) and len(v) == 2 and all(map(number, v)), f"{i}.{label}")
        return complex(*v)

    def interval(a, b):
        require(type(a) is int and type(b) is int and 0 <= a < b < n, "interval")
        return range(a, b+1)

    def windows(key, width):
        specs = plan.get(key, [])
        require(isinstance(specs, list) and (key != "spans" or specs), key)
        for part in specs:
            require(isinstance(part, list) and len(part) == width, key)
            yield part

    origins = [point(i, body[0]) for i in range(n)]
    axes = [point(i, body[1])-origins[i] for i in range(n)]
    require(all(abs(z) > 1e-6 for z in axes), "body axis")
    issues, movement, lifts = [], [], []
    for marker, a, b, travel, allowed in windows("spans", 5):
        ticks = interval(a, b)
        require(name(marker) and marker not in body and number(travel) and travel > 0
                and type(allowed) is int and 0 <= allowed < b-a, "movement limits")
        local = [(point(i, marker)-origins[i])/axes[i]*plan["size"] for i in ticks]
        require(all(math.isfinite(abs(z)) for z in local), "transformed point")
        run = still = peak = excursion = 0
        anchor = local[0]
        for prev, here in zip(local, local[1:]):
            peak = max(peak, abs(here-prev))
            excursion = max(excursion, abs(here-local[0]))
            if below(abs(here-anchor), .25):
                run += 1
                still = max(still, run)
            else:
                anchor = here
                run = 0
        movement.append(dict(marker=marker, first=a, last=b, excursion=excursion,
                             longest_still=still, peak_delta=peak))
        for failed, label in [(below(excursion, travel), "insufficient travel"),
                              (still > allowed, "held"), (below(plan["max_delta"], peak), "jump")]:
            if failed:
                issues.append(f"{marker} {a}-{b} {label}")

    plant_error = 0
    for marker, a, b, x, y in windows("plants", 5):
        require(number(x) and number(y), "plant target")
        points = [point(i, marker) for i in interval(a, b)]
        error = max(max(abs(v-complex(x, y)) for v in points),
                    max(abs(p-q) for p, q in zip(points, points[1:])))
        plant_error = max(plant_error, error)
        if below(tolerance, error):
            issues.append(f"{marker} {a}-{b} slipped")

    for marker, a, b, travel, clearance in windows("steps", 5):
        require(number(travel) and number(clearance) and min(travel, clearance) > 0, "step")
        points = [point(i, marker) for i in interval(a, b)]
        require(len(points) >= 3, "step interior")
        lift = min(points[0].imag, points[-1].imag)-min(z.imag for z in points[1:-1])
        distance = abs(points[-1].real-points[0].real)
        lifts.append(dict(marker=marker, horizontal=distance, lift=lift))
        if below(lift, clearance) or below(distance, travel):
            issues.append(f"{marker} {a}-{b} missing step")

    gap = None
    if "contact" in plan:
        c = plan["contact"]
        require(isinstance(c, list) and len(c) == 4 and c[0] != c[1], "contact")
        first, second, a, b = c
        gap = max(abs(point(i, first)-point(i, second)) for i in interval(a, b))
        if below(tolerance, gap):
            issues.append(f"{first}/{second} contact lost")
    return dict(ticks=n, spans=movement, max_plant_error=plant_error, steps=lifts,
                max_contact_gap=gap, issues=issues)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("draws", type=Path)
    args = parser.parse_args()
    try:
        report = assess(*(json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
                          for p in (args.plan, args.draws)))
        print(json.dumps(report, indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
