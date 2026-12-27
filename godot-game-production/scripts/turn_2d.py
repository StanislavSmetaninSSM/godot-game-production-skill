"""Check authored 2D views and hair samples in one uninterrupted turn arc."""
import math


def _finite(value):
    return type(value) in (float, int) and math.isfinite(value)


def inspect_arc(rows, first, last, views, *, locks=0, max_tip_step=None, min_alpha=1,
                max_exposure=None):
    """Require each ordered list of unique drawing IDs in full, allowing holds.

    max_exposure optionally caps consecutive samples per drawing, endpoints included.
    Indices are inclusive in a zero-based trace. For painted hair, each row also
    supplies one [root_x, root_y, scalp_alpha, tip_x, tip_y] per lock in stable
    order. Alpha is sampled on the underlying scalp at the final root, 0..255.
    The tip limit is in pixels per tick relative to its own root. This check
    does not prove visual similarity, volume, timing or occlusion.
    """
    if (not isinstance(rows, (list, tuple)) or type(first) is not int or type(last) is not int
            or not 0 <= first < last < len(rows) or not isinstance(views, dict) or not views
            or (max_exposure is not None and (type(max_exposure) is not int or max_exposure < 1))
            or type(locks) is not int or locks < 0 or not _finite(min_alpha)
            or not 0 < min_alpha <= 255
            or (locks and (not _finite(max_tip_step) or max_tip_step <= 0))):
        raise ValueError("invalid arc contract")
    for part, sequence in views.items():
        if (not isinstance(part, str) or not part.strip() or part in ('tick', 'locks')
                or not isinstance(sequence, (list, tuple)) or len(sequence) < 3
                or any(type(v) is not int for v in sequence) or len(set(sequence)) != len(sequence)):
            raise ValueError("need distinct start, intermediate and end drawing IDs")
    seen = {part: [] for part in views}
    previous = [None] * locks
    peak = 0.
    durations = dict.fromkeys(views, 0)
    longest = dict.fromkeys(views, 0)
    for tick in range(first, last + 1):
        row = rows[tick]
        if not isinstance(row, dict) or type(row.get("tick")) is not int or row['tick'] != tick:
            raise ValueError(f"missing tick {tick}")
        for part, sequence in views.items():
            view = row.get(part)
            history = seen[part]
            if type(view) is not int:
                raise ValueError(f"missing {part} at {tick}")
            if not history or view != history[-1]:
                if len(history) >= len(sequence) or view != sequence[len(history)]:
                    raise ValueError(f"unexpected {part} drawing {view} at {tick}")
                history.append(view)
                durations[part] = 0
            durations[part] += 1
            longest[part] = max(longest[part], durations[part])
            if max_exposure is not None and durations[part] > max_exposure:
                raise ValueError(f"{part} held too long at {tick}")
        if not locks:
            continue
        sample = row.get('locks')
        if not isinstance(sample, (list, tuple)) or len(sample) != locks:
            raise ValueError(f"missing hair at {tick}")
        for i, lock in enumerate(sample):
            if (not isinstance(lock, (list, tuple)) or len(lock) != 5
                    or not all(_finite(x) for x in lock) or not min_alpha <= lock[2] <= 255):
                raise ValueError(f"invalid hair sample or detached root {i} at {tick}")
            tip = (lock[3] - lock[0], lock[4] - lock[1])
            if not all(map(math.isfinite, tip)):
                raise ValueError(f"invalid offset at {tick}")
            if previous[i] is not None:
                step = math.dist(tip, previous[i])
                if step > max_tip_step:
                    raise ValueError(f"tip {i} jumped at {tick}")
                peak = max(peak, step)
            previous[i] = tip
    for part, sequence in views.items():
        if len(seen[part]) != len(sequence):
            raise ValueError(f"incomplete {part} turn")
    return {"longest_exposure": longest,
            "views": {part: len(values) for part, values in seen.items()}, "max_tip_step": peak}


def inspect_curl(sections, *, min_swing, max_tip_ratio, min_contrast):
    """Check a painted wavy lock in equally spaced cross sections from near root to tip.

    Samples contain lateral centre, opaque width and a 0..255 paint contrast.
    Swing is peak-to-peak centre displacement from the straight chord, divided
    by the first width. Apply only when the design calls for a tapered curl.
    """
    if (not isinstance(sections, (tuple, list)) or len(sections) < 4
            or not _finite(min_swing) or min_swing <= 0
            or not _finite(max_tip_ratio) or not 0 < max_tip_ratio < 1
            or not _finite(min_contrast) or not 0 < min_contrast <= 255):
        raise ValueError("invalid curl contract")
    for s in sections:
        if (not isinstance(s, (tuple, list)) or len(s) != 3
                or not all(_finite(x) for x in s) or s[1] <= 0 or not 0 <= s[2] <= 255):
            raise ValueError("invalid curl section")
    start, width, _ = sections[0]
    slope = (sections[-1][0] - start) / (len(sections) - 1)
    offsets = [s[0] - start - i*slope for i, s in enumerate(sections)]
    swing = (max(offsets) - min(offsets)) / width
    tip_ratio = sections[-1][1] / width
    contrast = min(s[2] for s in sections)
    if not math.isfinite(swing) or swing < min_swing:
        raise ValueError("curl too straight")
    if tip_ratio > max_tip_ratio:
        raise ValueError("missing taper")
    if contrast < min_contrast:
        raise ValueError("flat paint")
    return dict(swing=swing, tip_ratio=tip_ratio, contrast=contrast)
