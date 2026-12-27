"""Pair a real-time Godot frame log with native Windows visibility observations."""
import argparse
import json
import math
from pathlib import Path

from frame_pacing import measure


def _finite(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _check_options(args):
    if not isinstance(args, list) or not all(isinstance(arg, str) for arg in args):
        raise ValueError("expected an argument vector")
    for i, arg in enumerate(args):
        key, equals, value = arg.partition('=')
        if key == '--':
            break  # custom scene arguments
        if key in ('--fixed-fps', '--wid', '--headless', '--write-movie',
                   '--disable-render-loop', '--minimized', '--time-scale', '--disable-rendering'):
            raise ValueError(f"unsuitable playback option {key}")
        if key in ('--display-driver', '--rendering-driver'):
            driver = value if equals else next(iter(args[i+1:]), '')
            if driver in ('', 'headless', 'dummy'):
                raise ValueError("a real window and renderer are required")


def inspect_window(log, runtime, observation, *, count, width, height, fps=60, require_points=False):
    """Require matched post-draw and window evidence, then apply the existing budget.

    runtime is recorded inside Godot. observation is from a separate process
    sampling the same top-level HWND at least every 250 ms. Wall time binds
    the observations only. Frame timing uses the monotonic draw timestamps.
    """
    if not all(isinstance(obj, dict) for obj in (log, runtime, observation)):
        raise ValueError("expected three records")
    if not all(type(x) is int and x > 0 for x in (width, height, count, fps)):
        raise ValueError("expected positive integer dimensions, count and rate")
    mode = log.get('mode')
    if (mode not in ('play', 'live') or runtime.get('mode') != mode
            or observation.get('mode') != mode or observation.get('returncode') != 0
            or log.get('skips') != 0 or log.get('warm') or log.get('fixed_fps')):
        raise ValueError("not a complete live or play run")
    _check_options(observation.get('command'))
    if not observation['command'] or not observation['command'][0].strip():
        raise ValueError("missing native launch command")
    _check_options(runtime.get('args'))
    pid, hwnd = runtime.get('pid'), runtime.get('hwnd')
    if (type(pid) is not int or pid <= 0 or observation.get('pid') != pid
            or type(hwnd) is not int or hwnd <= 0 or runtime.get('bad_at') != -1
            or runtime.get('count') != count or runtime.get('width') != width
            or runtime.get('height') != height):
        raise ValueError("engine reported a different or invalid window")
    draws = log.get('draws')
    result = measure(draws, count=count, fps=fps)
    first, last = runtime.get('first'), runtime.get('last')
    if not (_finite(first) and _finite(last) and 0 < first < last
            and abs(last - first - result['seconds']) <= .05):
        raise ValueError("engine and observation time domains do not match")
    for field, row in (('first_us', draws[0]), ('last_us', draws[-1])):
        stamp = runtime.get(field)
        if type(stamp) is not int or abs(stamp - row[0]) > 5000:
            raise ValueError("window and draw endpoints must refer to the same frames")
    samples = observation.get('samples')
    if not isinstance(samples, list) or len(samples) < 2:
        raise ValueError("missing native samples")
    times, focused, hits, prev = [], 0, None, None
    origin = None
    max_elapsed_gap = 0.
    for sample in samples:
        if not isinstance(sample, (list, tuple)) or len(sample) != 3:
            raise ValueError("expected elapsed seconds, window state and wall time")
        elapsed, win, wall = sample
        if not (_finite(elapsed) and _finite(wall) and elapsed >= 0):
            raise ValueError("invalid sample clock")
        if origin is None:
            origin = elapsed, wall
        if abs((elapsed - origin[0]) - (wall - origin[1])) > .05:
            raise ValueError("cumulative clock drift")
        if prev is not None:
            dw, dm = wall - prev[1], elapsed - prev[0]
            if dw <= 0 or dm <= 0 or abs(dw - dm) > .05:
                raise ValueError("nonmonotonic sample or wall clock jump")
            if first <= prev[1] and wall <= last:
                max_elapsed_gap = max(max_elapsed_gap, dm)
        prev = elapsed, wall
        if not first <= wall <= last:
            continue
        if (not isinstance(win, dict) or win.get('hwnd') != hwnd
                or type(win.get('foreground')) is not bool
                or win.get('root') is not True or win.get('inside') is not True
                or any(win.get(k) is not False for k in ('child', 'owned', 'iconic', 'cloaked'))
                or (win.get('width'), win.get('height')) != (width, height)):
            raise ValueError(f"standalone window missing or invalid at {elapsed:.3f} s")
        points = win.get('points')
        if 'points' in win and (type(points) is not int or not 0 <= points <= 5):
            raise ValueError("invalid hit-test count")
        if require_points and points != 5:
            raise ValueError(f"five sampled points not confirmed at {elapsed:.3f} s")
        if points is not None:
            hits = (hits or 0) + (points == 5)
        times.append(wall)
        focused += win.get('foreground') is True
    boundaries = [first, *times, last]
    gap = max(max_elapsed_gap, max(b - a for a, b in zip(boundaries, boundaries[1:])))
    if not times or gap > .25:
        raise ValueError("incomplete native coverage of the draw interval")
    return dict(result, mode=mode, window_samples=len(times), foreground_samples=focused,
                five_point_samples=hits, max_gap_ms=gap*1000, width=width, height=height)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('draws', 'runtime', 'windows'):
        parser.add_argument(name, type=Path)
    for option in ('count', 'width', 'height'):
        parser.add_argument('--'+option, type=int, required=True)
    parser.add_argument('--fps', type=int, default=60)
    parser.add_argument('--require-points', action='store_true',
                        help='require the center and four inset corners to hit this HWND in every sample')
    args = parser.parse_args()
    try:
        records = [json.loads(p.read_text(encoding='utf-8-sig'))
                   for p in (args.draws, args.runtime, args.windows)]
        result = inspect_window(*records, count=args.count, width=args.width,
                                height=args.height, fps=args.fps,
                                require_points=args.require_points)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['stable'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
