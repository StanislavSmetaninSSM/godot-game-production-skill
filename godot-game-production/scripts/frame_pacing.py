"""Analyze consecutive monotonic post-draw samples from a real-time presentation."""
import argparse
import json
import math
from pathlib import Path


def measure(rows, *, count, fps=60):
    """Measure [microseconds, tick, ...] for ticks 0 through count-1.

    The strict target below describes the 60 Hz Ember fixture. Report all
    intervals so projects can apply a different explicit presentation budget.
    """
    if type(count) is not int or count < 2 or not isinstance(rows, list) or len(rows) != count:
        raise ValueError("expected the complete run of at least two frames")
    if type(fps) is not int or fps < 1:
        raise ValueError("fps must be a positive integer")
    times = []
    for tick, sample in enumerate(rows):
        if not isinstance(sample, (tuple, list)) or len(sample) < 2:
            raise ValueError(f"missing timestamp or tick at draw {tick}")
        stamp, index = sample[:2]
        if type(index) is not int or index != tick:
            raise ValueError(f"missing, duplicated or reordered tick at draw {tick}")
        if type(stamp) is not int or stamp < 0 or (times and stamp <= times[-1]):
            raise ValueError(f"invalid monotonic microseconds at draw {tick}")
        times.append(stamp)
    # One frame is exactly 1,000,000 in microseconds scaled by fps.
    # Compare integers so an inclusive quarter-frame boundary stays inclusive.
    deltas = [b-a for a, b in zip(times, times[1:])]
    dt = [x/1000 for x in deltas]
    ordered = sorted(dt)
    errors = sorted(abs(x*fps - 1_000_000) for x in deltas)
    phase = [abs((x-times[0])*fps - k*1_000_000) for k, x in enumerate(times)]
    per_ms = 1000*fps
    elapsed = times[-1]-times[0]
    expected = 1_000_000*(count-1)
    rate = expected/elapsed

    def percentile(series, fraction):
        return series[math.ceil(len(series)*fraction)-1]

    p99 = percentile(errors, .99)
    stable = (100*abs(expected-fps*elapsed) <= elapsed and p99 <= per_ms
              and max(errors) <= 250_000 and max(phase) <= 250_000)
    return dict(stable=stable, target_fps=fps, frames=count, intervals=len(dt),
                seconds=elapsed/1e6, mean_fps=rate, min_ms=min(dt),
                median_ms=percentile(ordered, .5), p95_ms=percentile(ordered, .95),
                p99_ms=percentile(ordered, .99), max_ms=max(dt),
                p99_abs_interval_error_ms=p99/per_ms, max_abs_interval_error_ms=max(errors)/per_ms,
                max_abs_phase_ms=max(phase)/per_ms, worst_phase_tick=phase.index(max(phase)),
                worst_interval_end_tick=dt.index(max(dt))+1,
                outside_one_ms=sum(x > per_ms for x in errors),
                outside_quarter_frame=sum(x > 250_000 for x in errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--fps", type=int, default=60)
    args = parser.parse_args()
    try:
        record = json.loads(args.log.read_text(encoding='utf-8-sig'))
        if not isinstance(record, dict) or record.get('mode') not in ('play', 'live'):
            raise ValueError("expected live or play, never a fixed-step film")
        if record.get('skips') or record.get('fixed_fps'):
            raise ValueError("skips or a forced simulation rate were recorded")
        result = measure(record.get('draws'), count=args.count, fps=args.fps)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['stable'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
