"""Phase-register a 2D or 3D joint path on alternating contacts. Standard library only."""
from math import dist, isfinite, sqrt
from statistics import fmean


def _vector(p):
    return (isinstance(p, (tuple, list)) and len(p) == 3
            and all(type(v) in (int, float) and isfinite(v) for v in p))


def _difference(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _mean(points):
    return tuple(map(fmean, zip(*points)))


def _rms(a, b):
    return sqrt(fmean(dist(x, y)**2 for x, y in zip(a, b)))


def _shape(path):
    centre = _mean(path)
    radius = _rms(path, [centre]*len(path))
    if radius <= 1e-9:
        raise ValueError("stationary cycle has no normalised shape")
    return [tuple(v/radius for v in _difference(p, centre)) for p in path]


def gesture_profile(points, origins, contacts, *, subdivisions=30):
    """Measure form and amplitude between successive contacts of the same foot.

    Supply equally sampled xyz lists in one fixed, non-rotating coordinate frame.
    Subtract an anatomical anchor per sample. Use a validated alternating list of
    integer touchdown indices, starting on either foot. Half-strides are each
    resampled on subdivisions equal intervals. Ignore partial cycles at the ends.
    Return phase_rms in input units, a dimensionless shape_rms after removing
    per-cycle translation and scalar size, and the closest pair of such shapes.
    Analyse each continuous passage separately. Reject stationary cycles.
    """
    if (not isinstance(points, (tuple, list)) or not isinstance(origins, (tuple, list))
            or len(points) != len(origins) or not all(map(_vector, points))
            or not all(map(_vector, origins)) or type(subdivisions) is not int
            or not 2 <= subdivisions <= 512):
        raise ValueError("invalid xyz samples or subdivisions")
    if (not isinstance(contacts, (tuple, list)) or len(contacts) < 5
            or any(type(t) is not int or not 0 <= t < len(points) for t in contacts)
            or any(b <= a for a, b in zip(contacts, contacts[1:]))):
        raise ValueError("need at least five ordered alternating contacts")
    path = list(map(_difference, points, origins))

    def half(a, b):
        for k in range(subdivisions):
            i, r = divmod((b-a)*k, subdivisions)
            lo, hi = path[a+i], path[a+i+1]
            yield tuple(x+(y-x)*r/subdivisions for x, y in zip(lo, hi))

    starts, cycles = [], []
    for k in range(0, len(contacts)-2, 2):
        a, b, c = contacts[k:k+3]
        starts.append(a)
        cycles.append([*half(a, b), *half(b, c), path[c]])
    shapes = list(map(_shape, cycles))

    def spread(group):
        mean = list(map(_mean, zip(*group)))
        return sqrt(fmean(_rms(row, mean)**2 for row in group))

    closest, first, second = min(
        (_rms(shape, shapes[j]), starts[i], starts[j])
        for i, shape in enumerate(shapes) for j in range(i+1, len(shapes)))
    return dict(cycles=len(cycles), phase_rms=spread(cycles), shape_rms=spread(shapes),
                worst_pair=dict(distance=closest, starts=[first, second]))


def planar_gesture_profile(points, origins, contacts, *, subdivisions=30):
    """Profile wrist vs shoulder or a direction marker vs its pivot in 2D.

    Pass equally sampled xy pairs from one fixed character plane, in pixels
    or consistent scene units. Contacts, outputs and errors follow gesture_profile.
    """
    def lift(path):
        if (not isinstance(path, (list, tuple))
                or any(not isinstance(p, (list, tuple)) or len(p) != 2 for p in path)):
            raise ValueError("expected xy pairs")
        return [(x, y, 0) for x, y in path]

    return gesture_profile(lift(points), lift(origins), contacts, subdivisions=subdivisions)
