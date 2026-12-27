"""Screen final 3D walk surfaces with NumPy. See references/3d/walk-surfaces.md."""
from itertools import combinations

import numpy as np


def _check_source(values):
    # NumPy can discard masks or silently promote mixed booleans to coordinates.
    if isinstance(values, (list, tuple)):
        for item in values:
            _check_source(item)
    elif (isinstance(values, (bool, np.bool_)) or np.ma.is_masked(values)
          or (isinstance(values, np.ndarray) and values.dtype.kind == "b")):
        raise ValueError("missing or boolean observation")


def _array(values, integer=False):
    _check_source(values)
    a = np.asarray(values)
    if a.dtype.kind not in ("iu" if integer else "iuf") or not np.isfinite(a).all():
        raise ValueError("expected finite numeric data of the correct type")
    return a if integer else a.astype(float, copy=False)


def _interval(ticks, first, count):
    if type(first) is not int or type(count) is not int or count < 2:
        raise ValueError("declare first tick and full sample count")
    ts = _array(ticks, integer=True)
    if ts.shape != (count,) or any(int(t) != first+i for i, t in enumerate(ts)):
        raise ValueError("missing, extra, duplicate or unordered samples")


def _limit(value):
    a = _array(value)
    if a.ndim or a < 0:
        raise ValueError("expected a nonnegative scalar limit")
    return float(a)


def paw_clearance(ticks, bounds, *, first, count, min_gap, contact, max_sink, min_support):
    """Check all six pairs every tick in a common fixed Y-up frame, ground at zero.

    Supply four named sequences of [lower_xyz, upper_xyz] bounds in scene units.
    A gap below budget or intersecting boxes need finer inspection. These bounds
    cannot prove penetration, evaluate slip or detect between-sample contacts.
    """
    _interval(ticks, first, count)
    if (not isinstance(bounds, dict) or len(bounds) != 4
            or any(not isinstance(k, str) or not k.strip() for k in bounds)
            or type(min_support) is not int or not 0 <= min_support <= 4):
        raise ValueError("need four named paws and an integer support budget")
    gap, contact, sink = map(_limit, (min_gap, contact, max_sink))
    names = sorted(bounds)
    boxes = {}
    for name in names:
        box = _array(bounds[name])
        if box.shape != (count, 2, 3) or np.any(box[:, 1] <= box[:, 0]):
            raise ValueError(f"missing, inverted or empty bounds for {name}")
        boxes[name] = box
    heights = np.stack([boxes[k][:, 0, 1] for k in names], axis=1)
    held = (heights >= -sink) & (heights <= contact)
    support = held.sum(axis=1)
    landings = [(first+1+int(i), names[j])
                for i, j in zip(*np.nonzero(~held[:-1] & held[1:]))]
    pairs = []
    for a, b in combinations(names, 2):
        x, y = boxes[a], boxes[b]
        delta = np.maximum(x[:, 0]-y[:, 1], y[:, 0]-x[:, 1])
        distance = _array(np.linalg.norm(np.maximum(delta, 0), axis=1))
        i = int(distance.argmin())
        suspect = (distance <= 0) | (distance < gap)
        pairs.append(dict(paws=(a,b), gap=float(distance[i]), tick=first+i,
                          suspect_count=int(suspect.sum()),
                          spans=_spans(suspect, first)))
    low, foot = np.unravel_index(heights.argmin(), heights.shape)
    clear = (support.min() >= min_support and heights.min() >= -sink
             and not any(p["suspect_count"] for p in pairs))
    return dict(clear=bool(clear), pairs=pairs, landings=landings,
                support_min=int(support.min()), support_tick=first+int(support.argmin()),
                floor_min=float(heights.min()), floor_tick=first+int(low), floor_paw=names[foot])


def _spans(mask, first):
    """Inclusive runs, including candidates on the first and last sample."""
    changes = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return [(first+int(a), first+int(b)-1) for a,b in changes.reshape(-1,2)]


def peak_stretch(rest, posed, edges):
    """Find the most elongated corresponding surface edge for one pose."""
    a, b, e = _array(rest), _array(posed), _array(edges, integer=True)
    if (a.ndim != 2 or a.shape[1] != 3 or a.shape != b.shape or e.ndim != 2
            or e.shape[1] != 2 or not len(e) or e.min() < 0 or e.max() >= len(a)):
        raise ValueError("expected matching vertices and valid edge pairs")
    u, v = e.T
    base = _array(np.linalg.norm(a[u]-a[v], axis=1))
    if np.any(base == 0):
        raise ValueError("zero rest length")
    ratio = _array(np.linalg.norm(b[u]-b[v], axis=1)/base)
    worst = int(ratio.argmax())
    return dict(edge=e[worst].tolist(), ratio=float(ratio[worst]))


def _area_vector(x):
    # x is [time, ring, point, xyz]. Area vector follows the polygon winding.
    centered = x - x.mean(axis=2, keepdims=True)
    vector = np.cross(centered, np.roll(centered, -1, axis=2)).sum(axis=2)*.5
    return vector, _array(np.linalg.norm(vector, axis=-1))


def _sections(x):
    vector, area = _area_vector(x)
    # Halfway along corresponding edges, a twist can pinch a tube whose two
    # original rings have perfect areas and longitudinal advances.
    _, mid_area = _area_vector(.5*(x[:, :-1] + x[:, 1:]))
    normal = vector / np.where(area == 0, 1., area)[..., None]
    # Check both ends of every strip. A single reversed ring must remain visible.
    edges = np.diff(x, axis=1)
    projections = np.stack([np.einsum("trpi,tri->trp", edges, side)
                            for side in (normal[:, :-1], normal[:, 1:])], axis=-1)
    return area, mid_area, _array(projections)


def tail_sections(ticks, rest, poses, *, first, count, area_limits, min_forward):
    """Compare corresponding rings to their own bind areas and signed edge advances.

    Use a consistently wound tube in base-to-tip order, without repeated closing
    points or a zero-radius pole. Supply the full time series, preserving point IDs.
    Ratios are dimensionless. Check separate tufts and silhouettes independently.
    """
    _interval(ticks, first, count)
    limits = _array(area_limits)
    limit = _limit(min_forward)
    if (limits.shape != (2,) or not 0 < limits[0] <= 1 <= limits[1]
            or not 0 < limit <= 1):
        raise ValueError("limits must include the undeformed surface")
    ref, series = _array(rest), _array(poses)
    if (ref.ndim != 3 or ref.shape[0] < 2 or ref.shape[1] < 3 or ref.shape[2] != 3
            or series.shape != (count, *ref.shape)):
        raise ValueError("incomplete or mismatched ring samples")
    area0, mid0, edges0 = _sections(ref[None])
    if (np.any(area0 <= 0) or np.any(mid0 <= 0)
            or np.any(np.linalg.norm(np.diff(ref, axis=1, append=ref[:, :1]), axis=2) == 0)
            or not (np.all(edges0 > 0) or np.all(edges0 < 0))):
        raise ValueError("use distinct points, positive areas and consistent forward rest edges")
    area, mid_area, edges = _sections(series)
    mid = _array(mid_area/mid0)
    ratio = _array(area/area0)
    forward = _array(edges/edges0)
    i, r, p, end = np.unravel_index(forward.argmin(), forward.shape)

    def report(series, flat_index):
        tick, ring = np.unravel_index(flat_index, series.shape)
        return dict(value=float(series[tick, ring]), tick=first+int(tick), ring=int(ring))

    ok = (min(ratio.min(), mid.min()) >= limits[0]
          and max(ratio.max(), mid.max()) <= limits[1] and forward.min() >= limit)
    return dict(clear=bool(ok), area_min=report(ratio, ratio.argmin()),
                area_max=report(ratio, ratio.argmax()),
                mid_area_min=report(mid, mid.argmin()), mid_area_max=report(mid, mid.argmax()),
                forward_min=dict(value=float(forward.min()), tick=first+int(i),
                                 ring=int(r), point=int(p), normal_ring=int(r+end)))
