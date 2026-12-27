"""Measure intentional variation of complete strides, and signed delay of a follower."""
import math


def _finite(x):
    return type(x) in (int, float) and math.isfinite(x)


def _sequence(a, size):
    return isinstance(a, (list, tuple)) and len(a) == size and all(_finite(v) for v in a)


def assess_steps(events, paws, *, bounds, min_ranges):
    """Measure repeated contacts of each paw on one steady straight.

    Supply one event per touchdown with integer paw and tick, a two-dimensional
    support-plane point and the maximum lift on the incoming swing. Rows must be
    strictly chronological. Bounds and minimum ranges are ordered as cycle ticks,
    stride length and lift. Exclude the first incoming lift per paw as it may be
    incomplete. Check foot order, support, speed, sliding and jitter separately.
    """
    if (type(paws) is not int or paws < 1 or not isinstance(events, (list, tuple))
            or not isinstance(bounds, (list, tuple)) or len(bounds) != 3
            or not _sequence(min_ranges, 3)):
        raise ValueError("invalid stride contract")
    for span, limit in zip(bounds, min_ranges):
        if (not _sequence(span, 2) or not 0 <= span[0] < span[1]
                or not 0 < limit <= span[1] - span[0]):
            raise ValueError("invalid range")
    tracks = [[] for _ in range(paws)]
    last = -1
    for e in events:
        if (not isinstance(e, dict) or type(e.get('paw')) is not int or not 0 <= e['paw'] < paws
                or type(e.get('tick')) is not int or e['tick'] <= last
                or not _sequence(e.get('point'), 2) or not _finite(e.get('lift')) or e['lift'] < 0):
            raise ValueError("bad contact or order")
        tracks[e['paw']].append(e)
        last = e['tick']
    result = []
    for i, track in enumerate(tracks):
        if len(track) < 4:
            raise ValueError(f"insufficient strides for paw {i}")
        values = [(b['tick']-a['tick'], math.dist(b['point'], a['point']), b['lift'])
                  for a, b in zip(track, track[1:])]
        report = {}
        for name, series, limits, spread in zip(('ticks', 'length', 'lift'), zip(*values), bounds, min_ranges):
            low, high = min(series), max(series)
            if not limits[0] <= low <= high <= limits[1] or high-low < spread:
                raise ValueError(f"paw {i} {name} outside bounds or too regular")
            report[name] = list(series)
        result.append(report)
    return result



def assess_lean(rows, *, min_each, minimum):
    """Check loading toward same-side support in a straight, four-beat walk.

    Supply (planted offsets, shoulder centre, hip centre) per tick. All values
    are signed lateral distances from the path on the same axis. Check contact
    count and order independently. Only two contacts on one side define a
    sample. Use for a rig with a visible shift during that support interval.
    """
    if (not isinstance(rows, (list, tuple)) or type(min_each) is not int or min_each < 1
            or not _finite(minimum) or minimum <= 0):
        raise ValueError("invalid loading contract")
    sides = {-1: 0, 1: 0}
    fore = rear = math.inf
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError("invalid loading record")
        paws, chest, hips = row
        if (not isinstance(paws, (list, tuple)) or not 2 <= len(paws) <= 4
                or not all(_finite(x) for x in paws) or not _finite(chest) or not _finite(hips)):
            raise ValueError("invalid supports or centres")
        if len(paws) != 2 or not (min(paws) > 0 or max(paws) < 0):
            continue
        side = 1 if paws[0] > 0 else -1
        sides[side] += 1
        fore = min(fore, chest * side)
        rear = min(rear, hips * side)
    if min(sides.values()) < min_each:
        raise ValueError("insufficient lateral support on both sides")
    if min(fore, rear) < minimum:
        raise ValueError("insufficient lean toward the planted pair")
    return dict(ticks=sum(sides.values()), min_fore=fore, min_rear=rear)


def lag_ticks(lead, follow, radius):
    """Return the signed shift and Pearson score with the strongest positive correlation.

    Positive ticks mean that follow occurs later. Use matching axes and constant
    sample spacing, with a search radius strictly below half a cycle. Use the
    same lead interval at every shift. Inspect periodic ambiguity independently.
    """
    if (type(radius) is not int or radius < 1 or not isinstance(lead, (tuple, list))
            or len(lead) < 4 * radius + 1 or not _sequence(lead, len(lead))
            or not _sequence(follow, len(lead))):
        raise ValueError("invalid lag window")
    def centered(row):
        mean = math.fsum(row) / len(row)
        d = [v - mean for v in row]
        scale = math.hypot(*d)
        if not math.isfinite(scale) or scale < 1e-10:
            raise ValueError("flat or invalid signal")
        return [v/scale for v in d]
    fixed = centered(lead[radius:-radius])
    scores = []
    for lag in range(-radius, radius+1):
        sample = centered(follow[radius+lag:len(lead)-radius+lag])
        scores.append((lag, math.fsum(a*b for a, b in zip(fixed, sample))))
    return max(scores, key=lambda pair: (pair[1], -abs(pair[0])))



def assess_swing(rows, *, min_progress_range, min_roll_range):
    """Compare complete swings of one foot after normalising time and distance.

    Each row contains progress at half the swing time, negative toe-down pitch
    during takeoff and positive pitch before landing. Choose one angle unit.
    """
    if (not isinstance(rows, (list, tuple)) or len(rows) < 3
            or not _finite(min_progress_range) or not 0 < min_progress_range < 1
            or not _finite(min_roll_range) or min_roll_range <= 0):
        raise ValueError("invalid swing contract")
    progress, roll = [], []
    for row in rows:
        if not _sequence(row, 3) or not (0 < row[0] < 1 and row[1] < 0 < row[2]):
            raise ValueError("invalid swing or missing toe roll")
        progress.append(row[0])
        roll.append(row[2] - row[1])
    spans = max(progress) - min(progress), max(roll) - min(roll)
    if (not _sequence(spans, 2) or spans[0] < min_progress_range or spans[1] < min_roll_range):
        raise ValueError("repeated swing shape or roll")
    return dict(progress_range=spans[0], roll_range=spans[1])


def assess_wave(signals, *, radius, minimum_delay, min_correlation, min_range):
    """Test successive delays of local tangent or bend signals from root to tip."""
    if (not isinstance(signals, (list, tuple)) or len(signals) < 3
            or type(radius) is not int or type(minimum_delay) is not int
            or not 0 < minimum_delay < radius or not _finite(min_correlation)
            or not 0 < min_correlation <= 1 or not _finite(min_range) or min_range <= 0):
        raise ValueError("invalid wave contract")
    lags, scores = [], []
    for lead, follow in zip(signals, signals[1:]):
        lag, score = lag_ticks(lead, follow, radius)
        if min(max(x) - min(x) for x in (lead, follow)) < min_range:
            raise ValueError("insufficient bend")
        if not minimum_delay <= lag < radius or score < min_correlation:
            raise ValueError("no clear travelling wave")
        lags.append(lag)
        scores.append(score)
    return dict(lags=lags, correlations=scores)


def assess_sections(rows, *, min_area_ratio, min_forward_ratio):
    """Check the worst relative section area and longitudinal edge per frame.

    Area is relative to the authored profile. Project corresponding vertex
    edges on the local segment axis and divide by segment length. A nonpositive
    projection indicates local reversal. Test contact and shading separately.
    """
    if (not isinstance(rows, (list, tuple)) or not rows
            or not all(_finite(x) and 0 < x <= 1 for x in (min_area_ratio, min_forward_ratio))):
        raise ValueError("invalid section contract")
    for row in rows:
        if not _sequence(row, 2) or row[0] < min_area_ratio or row[1] < min_forward_ratio:
            raise ValueError("collapsed or reversed section")
    return dict(area_min=min(r[0] for r in rows), forward_min=min(r[1] for r in rows))


def assess_rhythm(events, reference, *, fast_max, slow_min, min_mean_shift):
    """Test a staged change of cadence in two matched straight walking takes.

    Each item is (touchdown tick, anatomical paw index). Require one four-paw
    order on both takes. Measure periods between contacts of the same paw.
    Each tempo must be sustained across four successive periods involving all
    four paws. Remove a constant start offset when comparing contact times.
    Choose thresholds from the shot and test support and swing paths separately.
    """
    if (not isinstance(events, (list, tuple)) or not isinstance(reference, (list, tuple))
            or len(events) != len(reference) or len(events) < 12
            or type(fast_max) is not int or type(slow_min) is not int
            or not 0 < fast_max < slow_min or not _finite(min_mean_shift) or min_mean_shift <= 0):
        raise ValueError("invalid rhythm contract")
    order = []
    for take in (events, reference):
        last = -1
        for i, row in enumerate(take):
            if (not isinstance(row, (list, tuple)) or len(row) != 2
                    or type(row[0]) is not int or row[0] <= last
                    or type(row[1]) is not int or not 0 <= row[1] < 4):
                raise ValueError("invalid contact")
            if len(order) < 4:
                if row[1] in order:
                    raise ValueError("duplicate paw")
                order.append(row[1])
            if row[1] != order[i % 4]:
                raise ValueError("different footfall order")
            last = row[0]
    periods = [b[0]-a[0] for a, b in zip(events, events[4:])]
    windows = [periods[i:i+4] for i in range(len(periods)-3)]
    fast = next((i for i, group in enumerate(windows) if max(group) <= fast_max), None)
    slow = next((i for i, group in enumerate(windows) if min(group) >= slow_min), None)
    if fast is None or slow is None:
        raise ValueError("no sustained change across all four paws")
    offset = events[0][0] - reference[0][0]
    shifts = [x[0]-y[0]-offset for x, y in zip(events, reference)]
    mean = sum(abs(x) for x in shifts)/len(shifts)
    if mean < min_mean_shift:
        raise ValueError("timing still too close to reference")
    return dict(periods=periods, fast_start=fast, slow_start=slow,
                shifts=shifts, mean_abs_shift=mean)



def _longest_run(ticks, stride, tolerance, separation):
    durations = [b-a for a,b in zip(ticks,ticks[1:])]
    best = None
    for lag in range(stride, len(durations), stride):
        n = 0
        for i in range(len(durations)-1-lag, -1, -1):
            j = i+lag
            if abs(durations[i]-durations[j]) > tolerance:
                n = 0
                continue
            n = min(n+1, lag)
            if ticks[j]-ticks[i] < separation:
                continue
            starts = [ticks[i], ticks[j]]
            if (best is None or n > best['count']
                    or (n == best['count'] and starts < best['starts'])):
                best = dict(count=n, starts=starts, ends=[ticks[i+n], ticks[j+n]])
    return best


def contact_runs(events, *, tolerance, separation):
    """Measure matching intervals on the combined clock and each paw's clock.

    Supply an uninterrupted four-beat walk as ordered (tick, paw) contacts.
    The four distinct paw IDs are 0..3. The first four establish their order.
    Use tolerance per interval and minimum start separation in integer ticks.
    Return the longest non-overlapping pair for each comparison or None.
    A match can begin on another paw in any_start. In same_start both
    passages start with the same paw. Paws are reported in anatomical ID order.
    """
    if (not isinstance(events, (tuple, list)) or len(events) < 12
            or type(tolerance) is not int or tolerance < 0
            or type(separation) is not int or separation < 1):
        raise ValueError("invalid contact window")
    ticks, order = [], []
    paws = [[] for _ in range(4)]
    for i, row in enumerate(events):
        if (not isinstance(row, (list,tuple)) or len(row) != 2
                or type(row[0]) is not int or row[0] < 0 or (ticks and row[0] <= ticks[-1])
                or type(row[1]) is not int or not 0 <= row[1] < 4):
            raise ValueError("invalid event")
        t,p = row
        if i < 4:
            if p in order:
                raise ValueError("duplicate paw")
            order.append(p)
        if order[i%4] != p:
            raise ValueError("broken gait order")
        ticks.append(t)
        paws[p].append(t)
    return dict(any_start=_longest_run(ticks,1,tolerance,separation),
                same_start=_longest_run(ticks,4,tolerance,separation),
                paws=[_longest_run(ts,1,tolerance,separation) for ts in paws])


def _matches_suffix(seq, limits):
    # Only the suffix has changed. Include overlaps to catch short loops.
    for error, maximum in limits.items():
        end = len(seq)-1
        for i in range(maximum,end):
            if abs(seq[i]-seq[end]) <= error and all(
                    abs(seq[i-j]-seq[end-j]) <= error for j in range(1,maximum+1)):
                return True
    return False


def plan_footfalls(targets, *, gaps, periods, max_change, limits, paw_limits,
                   max_period_change=None, budget=20000):
    """Plan integer intervals between successive landings of a four-beat walk.

    Supply desired gaps in ticks, inclusive gap and same-paw period bounds,
    and the largest change between successive gaps. Each limits dictionary
    maps a tolerance to the maximum run of similar intervals. Apply limits
    to all landings and paw_limits to each paw's complete periods. Optionally
    constrain changes between consecutive periods of the same paw. Return
    one gap per target. Raise ValueError on invalid inputs, infeasibility
    or budget exhaustion. Check reach, support and swing durations separately.
    """
    def positive(v):
        return type(v) is int and v > 0

    if (not isinstance(targets, (list,tuple)) or not targets
            or not all(_finite(t) and t > 0 for t in targets)
            or not all(isinstance(pair,(tuple,list)) and len(pair)==2
                       and all(map(positive,pair)) and pair[0]<=pair[1]
                       for pair in (gaps,periods))
            or not all(isinstance(d,dict) and d and all(
                type(e) is int and e >= 0 and positive(n) for e,n in d.items())
                       for d in (limits,paw_limits))
            or (max_period_change is not None and not positive(max_period_change))
            or not positive(max_change) or not positive(budget)):
        raise ValueError("invalid footfall constraints")
    seq, stack = [], []
    cycles = [[] for _ in range(4)]

    def options():
        candidates = []
        for n in range(gaps[0],gaps[1]+1):
            if seq and abs(n-seq[-1]) > max_change:
                continue
            stride = sum(seq[-3:])+n
            if len(seq)>=3 and not periods[0]<=stride<=periods[1]:
                continue
            history = cycles[(len(seq)+1)%4]
            if (history and max_period_change is not None
                    and abs(stride-history[-1]) > max_period_change):
                continue
            cost = abs(n-targets[len(seq)])
            if len(seq)>=4:
                cost += .12*abs(n-seq[-4])
            candidates.append((cost,n))
        return sorted(candidates,reverse=True)

    def undo():
        if len(seq)>=4:
            cycles[len(seq)%4].pop()
        seq.pop()

    while len(seq)<len(targets):
        if len(stack)==len(seq):
            stack.append(options())
        if not stack[-1]:
            stack.pop()
            if not seq:
                raise ValueError("no feasible passage")
            undo()
            continue
        if budget==0:
            raise ValueError("footfall search budget exhausted")
        budget-=1
        seq.append(stack[-1].pop()[1])
        paw=cycles[len(seq)%4]
        if len(seq)>=4:
            paw.append(sum(seq[-4:]))
        if _matches_suffix(seq,limits) or _matches_suffix(paw,paw_limits):
            undo()
    return seq
