"""Account for every drawn tick of two consecutive live passes at 60 Hz."""
import math
from frame_pacing import measure


def _series(values):
    ordered = sorted(values)
    return dict(mean=sum(values)/len(values), p95=ordered[math.ceil(.95*len(values))-1],
                max=ordered[-1], peak_tick=values.index(ordered[-1]))


def analyze(rows, *, lap, video_bytes, p95_ms, worst_ms):
    """Validate a cold/warm pair. Window visibility and RSS are checked separately."""
    if (type(lap) is not int or lap < 2 or type(video_bytes) is not int or video_bytes <= 0
            or any(type(v) not in (float, int) or not math.isfinite(v) or v <= 0
                   for v in (p95_ms, worst_ms)) or p95_ms > worst_ms):
        raise ValueError("invalid route budget")
    if not isinstance(rows, list) or len(rows) != 2*lap:
        raise ValueError("expected two full passes")
    for t, row in enumerate(rows):
        if (not isinstance(row, list) or len(row) != 11 or
                any(type(v) is not int or v < 0 for v in row) or
                row[1:3] != [t, t] or not all(row[6:9])):
            raise ValueError(f"invalid telemetry at draw {t}")
        if t >= lap and row[9:] != rows[t-lap][9:]:
            raise ValueError(f"different object or effect count at draw {t}")

    def summarize(part):
        cadence = measure([[r[0], i] for i, r in enumerate(part)], count=len(part))
        out = dict(cadence=cadence)
        for j, key in enumerate(('character_us', 'world_us', 'effects_us', 'calls',
                                 'primitives', 'video_bytes'), start=3):
            out[key] = _series([r[j] for r in part])
        out['within_budget'] = bool(cadence['stable'] and cadence['p95_ms'] <= p95_ms
                                    and cadence['max_ms'] <= worst_ms
                                    and out['video_bytes']['max'] <= video_bytes)
        return out

    # The full take also checks the interval straddling the lap boundary.
    total = summarize(rows)
    runs = [summarize(rows[:lap]), summarize(rows[lap:])]
    return dict(total=total, laps=runs, peak_video_bytes=total['video_bytes']['max'],
                within_budget=all(x['within_budget'] for x in [total, *runs]))


def compare(before, after, **budget):
    """Compare on equal requested counts. Independently compare game traces and images."""
    base = analyze(before, **budget)
    candidate = analyze(after, **budget)
    if any(x[9:] != y[9:] for x, y in zip(before, after)):
        raise ValueError("workload mismatch")
    return dict(before=base, after=candidate,
                mean_calls_saved=base['total']['calls']['mean']-candidate['total']['calls']['mean'])

def check_replay(rows, *, lap, reference=None):
    """Compare two complete passes and optionally an independent reference pass.

    Use ordered flat JSON arrays of discrete or pre-quantized gameplay values.
    Hardware counters and absolute process times do not belong in this trace.
    """
    if type(lap) is not int or lap < 2 or not isinstance(rows, list) or len(rows) != 2*lap:
        raise ValueError("incomplete replay")
    if reference is None:
        reference = rows[:lap]
    if not isinstance(reference, list) or len(reference) != lap:
        raise ValueError("incomplete reference")

    def signature(row):
        if not isinstance(row, list) or not row or any(type(x) not in (bool, int, str) for x in row):
            raise ValueError("expected nonempty flat arrays of bool, int or str")
        return [(type(v), v) for v in row]

    for t, actual in enumerate(rows):
        if signature(actual) != signature(reference[t % lap]):
            raise ValueError(f"state diverged at tick {t} (local {t % lap})")
