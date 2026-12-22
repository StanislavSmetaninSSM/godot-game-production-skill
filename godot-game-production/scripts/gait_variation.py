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
