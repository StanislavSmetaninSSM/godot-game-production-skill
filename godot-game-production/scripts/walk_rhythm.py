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
    sides, landings, intervals = _samples(swings)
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


def _samples(swings):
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
    return sides, landings, intervals


def recurrence(swings, *, max_tick_difference, height_error, distance_error, path_error):
    """Find recurring groups in a long, alternating, single-direction walk.

    Use the same swing format and support checks as inspect_biped. Compare each
    foot to itself at even offsets with at least three periods available. The
    incoming landing interval of the first event is unknown. Exclude it from
    interval comparison only. Return the strongest match, preferring the
    shortest lag in a tie, plus every lag for inspection. These are observations,
    not a perceptual threshold or a requirement that a walk be irregular.
    """
    if (not isinstance(swings, (list, tuple)) or len(swings) < 12
            or type(max_tick_difference) is not int or max_tick_difference < 0
            or not all(_number(v) and v >= 0 for v in (height_error, distance_error, path_error))):
        raise ValueError("need a long walk and finite error tolerances")
    sides, landings, _ = _samples(swings)
    order = swings[0][1]
    seq = [sides[order ^ (i % 2)][i//2] for i in range(len(swings))]
    gaps = [None] + [b-a for a,b in zip(landings,landings[1:])]
    reports = []
    for lag in range(2, len(seq)//3 + 1, 2):
        longest = streak = hits = timing = shape = 0
        for i in range(len(seq)-lag):
            j = i+lag
            a,h,x,p = seq[i]
            b,k,y,q = seq[j]
            timed = (abs(a-b) <= max_tick_difference and
                     (i == 0 or abs(gaps[i]-gaps[j]) <= max_tick_difference))
            path = sum(hypot(u-s,v-t) for (u,v),(s,t) in zip(p,q))/len(p)
            alike = abs(h-k) <= height_error and abs(x-y) <= distance_error and path <= path_error
            timing += timed
            shape += alike
            streak = streak+1 if timed and alike else 0
            hits += int(streak > 0)
            longest = max(longest, streak)
        count = len(seq)-lag
        reports.append(dict(period=lag, fraction=hits/count, consecutive_matches=longest,
                            timing_fraction=timing/count, shape_fraction=shape/count))
    best = max(reports, key=lambda r: (r['fraction'],r['consecutive_matches']))
    return dict(**best, offsets=reports)



def matching_intervals(heel_ticks, *, max_tick_difference, min_separation_ticks, same_foot=True):
    """Find two distinct passages with similar footfall timing alone.

    Supply integer landing ticks in strict order from alternating feet. Compare
    runs starting on the same foot by default. Set same_foot=False to catch
    a repeated rhythm beginning on either foot. The two windows may share an endpoint but never
    an interval. Tolerance applies to each duration, not cumulative drift.
    Return the longest pair (earliest starts on ties), or None if none match.
    """
    if (type(same_foot) is not bool or not isinstance(heel_ticks, (list, tuple)) or len(heel_ticks) < 2
            or any(type(t) is not int or t < 0 for t in heel_ticks)
            or type(max_tick_difference) is not int or max_tick_difference < 0
            or type(min_separation_ticks) is not int or min_separation_ticks < 1):
        raise ValueError("need nonnegative ticks, tolerance and positive separation")
    gaps = [b-a for a, b in zip(heel_ticks, heel_ticks[1:])]
    if min(gaps) <= 0:
        raise ValueError("landing times must increase")
    best = None
    stride = 2 if same_foot else 1
    for offset in range(stride, len(gaps), stride):
        run = 0
        for i in range(len(gaps)-offset-1, -1, -1):
            j = i+offset
            if abs(gaps[i]-gaps[j]) > max_tick_difference:
                run = 0
                continue
            run = min(offset, run+1)
            if heel_ticks[j]-heel_ticks[i] < min_separation_ticks:
                continue
            starts = [heel_ticks[i], heel_ticks[j]]
            if (best is None or run > best['intervals']
                    or (run == best['intervals'] and starts < best['ticks'])):
                best = dict(intervals=run, ticks=starts,
                            end_ticks=[heel_ticks[i+run], heel_ticks[j+run]])
    return best



def plan_steps(targets, heel_offsets, *, max_change, max_interval_change, limits,
               search_budget=20000):
    """Fit a finite walking passage to desired durations, in integer ticks.

    Supply a positive duration target per step and a map of feasible integer
    durations to the tick of heel contact within each step. Use a single rig,
    fixed cadence sample rate and a shared contact convention for both legs.
    Each limits entry maps a per-interval tolerance to the longest allowed
    matching run. Check both parities, including overlapping runs. Bound
    consecutive changes in step duration and in actual landing interval.
    The deterministic search is for offline authoring. It may miss the desired
    pace or run out of budget. Validate the rendered result and travel separately.
    """
    positive = lambda n: type(n) is int and n > 0
    if (not isinstance(targets, (list, tuple)) or not targets
            or not all(_number(t) and t > 0 for t in targets)
            or not isinstance(heel_offsets, dict) or not heel_offsets
            or not all(positive(n) and positive(h) and h <= n for n,h in heel_offsets.items())
            or not isinstance(limits, dict) or not limits
            or not all(type(e) is int and e >= 0 and positive(n) for e,n in limits.items())
            or not all(positive(n) for n in (max_change, max_interval_change, search_budget))):
        raise ValueError("invalid duration, heel tick, search budget or limits")

    steps, gaps, choices = [], [], []

    def candidates():
        options = []
        for n, heel in heel_offsets.items():
            delta = n-steps[-1] if steps else 0
            if abs(delta) > max_change:
                continue
            interval = steps[-1]-heel_offsets[steps[-1]]+heel if steps else None
            if gaps and abs(interval-gaps[-1]) > max_interval_change:
                continue
            # Prefer the intended cadence and smooth changes. Never move a
            # support already chosen without backtracking the dependent steps.
            bend = delta-(steps[-1]-steps[-2]) if len(steps)>1 else 0
            cost = abs(n-targets[len(steps)])+.12*abs(delta)+.09*abs(bend)
            options.append((cost, n, interval))
        return sorted(options, reverse=True)

    def repeats():
        # Only the last window changed. Also reject short repeating motifs
        # where the windows share some intervals (e.g. ABABABAB).
        for error, count in limits.items():
            last = len(gaps)-count-1
            for i in range(last):
                if abs(gaps[i]-gaps[last]) <= error and all(
                        abs(gaps[i+j]-gaps[last+j]) <= error for j in range(1, count+1)):
                    return True
        return False

    while len(steps) < len(targets):
        if len(choices) == len(steps):
            choices.append(candidates())
        if not choices[-1]:
            choices.pop()
            if not steps:
                raise ValueError("no feasible sequence")
            steps.pop()
            if gaps:
                gaps.pop()
            continue
        if search_budget == 0:
            raise ValueError("step search budget exceeded")
        search_budget -= 1
        _, n, interval = choices[-1].pop()
        if interval is not None:
            gaps.append(interval)
            if repeats():
                gaps.pop()
                continue
        steps.append(n)
    return steps
