"""Diagnostics for a directed, intentionally varied two-foot walk on one support."""
from math import hypot, isfinite


def _number(v):
    return type(v) in (int, float) and isfinite(v)


def _spread(values):
    return max(values) - min(values)


def _profile(path, distance, height):
    # Compare five interior phases, independent of duration, origin and scale.
    result = []
    for part in range(1, 6):
        left, fraction = divmod((len(path)-1)*part, 6)
        a, b = path[left:left+2]
        x, y = (m + (n-m)*fraction/6 for m, n in zip(a, b))
        result.append(((x-path[0][0])/distance, y/height))
    return result


def inspect_biped(swings, *, min_interval_span, min_air_span, min_height_span,
                   min_travel_span, min_path_delta):
    """Require variation within each leg, plus changes in landing intervals.

    Supply (last support tick, anatomical leg 0 or 1, samples) per swing,
    alternating in time. Sample every tick from last toe support through
    heel contact, including both. Each pair gives forward position of a
    fixed foot landmark and nonnegative sole clearance in support space.
    Set the first and last clearance to zero only after checking contact
    and rounding measured subpixel errors. Use a single uninterrupted walk.
    """
    limits = (min_interval_span, min_air_span, min_height_span,
              min_travel_span, min_path_delta)
    if not all(_number(v) and v > 0 for v in limits):
        raise ValueError("positive finite limits required")
    if not isinstance(swings, (list, tuple)) or len(swings) < 4:
        raise ValueError("need two complete swings per leg")
    sides = [[], []]
    landings = []
    previous = None
    for row in swings:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError("expected a complete swing")
        tick, side, path = row
        if (type(tick) is not int or tick < 0 or type(side) is not int or side not in (0, 1)
                or previous == side or (landings and tick < landings[-1])):
            raise ValueError("invalid order or overlapping flight")
        if not isinstance(path, (list, tuple)) or len(path) < 3:
            raise ValueError("missing samples")
        for i, sample in enumerate(path):
            if (not isinstance(sample, (list, tuple)) or len(sample) != 2
                    or not all(map(_number, sample))
                    or (sample[1] != 0 if i in (0, len(path)-1) else sample[1] <= 0)):
                raise ValueError("invalid support or flight samples")
        travel = path[-1][0] - path[0][0]
        if not isfinite(travel) or travel <= 0:
            raise ValueError("expected forward movement")
        height = max(y for x, y in path)
        profile = _profile(path, travel, height)
        if not all(isfinite(x) and isfinite(y) for x, y in profile):
            raise ValueError("invalid profile")
        sides[side].append((len(path)-2, height, travel, profile))
        landings.append(tick+len(path)-1)
        previous = side
    intervals = [b-a for a, b in zip(landings, landings[1:])]
    if _spread(intervals) < min_interval_span:
        raise ValueError("constant landing intervals")
    result = []
    for seq in sides:
        air, heights, travel, profiles = zip(*seq)
        deltas = [sum(hypot(x-u, y-v) for (x, y), (u, v) in zip(a, b))/len(a)
                  for a, b in zip(profiles, profiles[1:])]
        metrics = dict(air_span=_spread(air), height_span=_spread(heights),
                       travel_span=_spread(travel), path_delta=sum(deltas)/len(deltas))
        for name, limit in zip(metrics, limits[1:]):
            if metrics[name] < limit:
                raise ValueError("insufficient variation in "+name)
        result.append(dict(**metrics, air=air, heights=heights, travel=travel))
    return dict(landings=landings, intervals=intervals, sides=result)
