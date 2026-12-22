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
