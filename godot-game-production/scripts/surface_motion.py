"""Check signed strand-to-body probes and per-eye visible aperture traces."""
from math import isfinite


def _valid(x):
    return type(x) in (int, float) and isfinite(x)


def inspect_tufts(frames, *, count):
    """Check a root, one or more free-section samples and a tip per lock.

    Distances are negative inside the skin, positive outside. The caller
    computes these on the final deformed surface. This test does not detect
    triangle crossings between probes or verify the chosen attachment.
    """
    if type(count) != int or count < 1 or len(frames) != count:
        raise ValueError("complete frame sequence required")
    if not frames[0]:
        raise ValueError("no strand data")
    widths = [len(lock) for lock in frames[0]]
    if min(widths) < 3:
        raise ValueError("missing free-section samples")
    high = -float("inf")
    low = float("inf")
    bad = 0
    first = None
    for tick, row in enumerate(frames):
        if [len(lock) for lock in row] != widths:
            raise ValueError("inconsistent number of probes")
        for part, lock in enumerate(row):
            if not all(_valid(x) for x in lock):
                raise ValueError("non-finite or non-numeric distance")
            high = max(high, lock[0])
            low = min(low, *lock[1:])
            if lock[0] >= 0 or min(lock[1:]) <= 0:
                bad += 1
                if first is None:
                    first = (tick, part)
    return dict(clear=bad == 0, bad_lock_frames=bad, first_bad=first,
                frames=count, locks=len(widths), max_root=high, min_free=low)


def inspect_blink(rows, *, closed):
    """Check both eyes across one open-to-open blink, including intermediate poses.

    Input rows contain visible aperture per eye, normalized to a fully open
    reference. Use a frontal surface or a registered mask, not an occluded eye.
    Verify lid contour and constant iris size separately.
    """
    if type(closed) != int or not 0 < closed < len(rows)-1:
        raise ValueError("expected an interior closure index")
    for row in rows:
        if len(row) != 2 or not all(_valid(x) and 0 <= x <= 1 for x in row):
            raise ValueError("expected two normalized aperture values")
    def passes(a):
        return (a[0] == a[-1] == 1 and a[closed] == 0
                and all(x >= y for x, y in zip(a[:closed], a[1:closed+1]))
                and all(x <= y for x, y in zip(a[closed:], a[closed+1:]))
                and any(0 < x < 1 for x in a[:closed])
                and any(0 < x < 1 for x in a[closed+1:]))
    checks = [passes(a) for a in zip(*rows)]
    return dict(closed=all(checks), per_eye=checks, samples=len(rows))
