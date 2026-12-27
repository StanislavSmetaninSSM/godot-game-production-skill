"""Score measured face masks and head-local tracks. The caller registers the views."""
from math import isclose
from sys import float_info


def _number(value):
    return type(value) in (int, float) and -float_info.max <= value <= float_info.max


def _sequence(rows, minimum, count):
    if (type(count) is not int or count < minimum
            or not isinstance(rows, (list, tuple)) or len(rows) != count):
        raise ValueError(f"expected a complete sequence of at least {minimum} samples")


def _pair(row):
    return isinstance(row, (list, tuple)) and len(row) == 2


def inspect_contour(rows, *, count):
    """Check (visible feature pixels, subset outside the host) per planned view.

    A fully occluded feature in one view is legal. A series with no signal
    cannot establish containment. Call separately for each feature and side.
    """
    _sequence(rows, 1, count)
    for i, row in enumerate(rows):
        if (not _pair(row) or any(type(x) is not int for x in row)
                or not 0 <= row[1] <= row[0]):
            raise ValueError(f"expected total and leaked pixel counts at view {i}")
    visible = sum(row[0] for row in rows)
    worst = max(row[1] for row in rows)
    first = next((i for i, row in enumerate(rows) if row[1]), None)
    return dict(ok=visible > 0 and worst == 0, visible_px=visible,
                max_leak_px=worst, first_bad=first, views=count)


def _descending(values, noise):
    # Bound total backtracking from the low so far, including many tiny steps.
    low = values[0]
    for value in values[1:]:
        if value > low + noise:
            return False
        low = min(low, value)
    return True


def inspect_blink(rows, *, max_step=.32, open_min=.98, closed_max=0., noise=.01):
    """Check one bilateral blink in consecutive (left, right) visible areas.

    Normalize each eye to its own open area. Thresholds are fractions of that
    area. The default step limit is for the 60 Hz Ember study. peak_frame
    indexes the second sample of the steepest step, starting at zero.
    """
    if (not all(_number(x) for x in (open_min, closed_max, noise, max_step))
            or not 0 <= closed_max < open_min <= 1 or not 0 < max_step <= 1
            or not 0 <= noise < open_min - closed_max):
        raise ValueError("invalid aperture thresholds")
    if not isinstance(rows, (list, tuple)) or len(rows) < 3:
        raise ValueError("expected open, closed and reopened observations")
    for i, row in enumerate(rows):
        if not _pair(row) or not all(_number(x) and 0 <= x <= 1 for x in row):
            raise ValueError(f"expected two normalized visible areas at sample {i}")

    def eye(values):
        steps = [abs(b - a) for a, b in zip(values, values[1:])]
        peak = max(steps)
        closed = [i for i, value in enumerate(values) if value <= closed_max]
        first = closed[0] if closed else None
        last = closed[-1] if closed else None

        def approach(part):
            return (part[0] >= open_min and _descending(part, noise)
                    and any(closed_max < x < open_min for x in part))

        complete = (bool(closed) and last - first + 1 == len(closed)
                    and approach(values[:first + 1]) and approach(values[last:][::-1]))
        smooth = peak <= max_step or isclose(peak, max_step, rel_tol=1e-12)
        return dict(ok=complete and smooth, max_step=peak, peak_frame=steps.index(peak) + 1,
                    first_closed=first, last_closed=last, closed_frames=len(closed))

    eyes = [eye(values) for values in zip(*rows)]
    together = sum(max(pair) <= closed_max for pair in rows)
    return dict(ok=together > 0 and all(e['ok'] for e in eyes), per_eye=eyes,
                max_step=max(e['max_step'] for e in eyes), both_closed_frames=together,
                samples=len(rows))


def inspect_expression(frames, *, count, min_ranges):
    """Check required named scalar excursions across consecutive zero-based frames.

    Measure in head coordinates, using the same units for each channel and
    its positive minimum range. A passing range alone cannot establish intent.
    """
    _sequence(frames, 2, count)
    if not isinstance(min_ranges, dict) or not min_ranges:
        raise ValueError("expected at least one required channel")
    for name, minimum in min_ranges.items():
        if (not isinstance(name, str) or not name.strip() or name == 'frame'
                or not _number(minimum) or minimum <= 0):
            raise ValueError("expected named channels with positive minimum ranges")
    for i, row in enumerate(frames):
        if not isinstance(row, dict) or type(row.get('frame')) is not int or row['frame'] != i:
            raise ValueError(f"missing, duplicate or reordered frame at {i}")
        for name in min_ranges:
            if not _number(row.get(name)):
                raise ValueError(f"missing or invalid {name} at frame {i}")
    ranges = {}
    flat = []
    for name, minimum in min_ranges.items():
        values = [row[name] for row in frames]
        span = max(values) - min(values)
        if not _number(span):
            raise ValueError(f"invalid range for {name}")
        ranges[name] = span
        if span < minimum and not isclose(span, minimum, rel_tol=1e-12):
            flat.append(name)
    return dict(ok=not flat, ranges=ranges, flat=flat, frames=count)
