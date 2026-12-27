"""Measure evaluated 3D equipment tracks. See references/3d/equipment.md."""
import numpy as np

from walk_surfaces import _array, _interval, _limit, _spans


def _points(shape, *tracks):
    for values in tracks:
        a = _array(values)
        if a.shape != (*shape, 3) or not np.isfinite(a).all():
            raise ValueError(f"expected complete XYZ tracks for {shape}")
        yield a


def _dot(a, b):
    return np.sum(a * b, axis=-1)


def _unit(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    if not np.isfinite(length).all() or np.any(length <= 0):
        raise ValueError("degenerate direction or landmark pair")
    return v / length


def _angle(a, b):
    # atan2 remains sensitive near both 0 and 180 degrees.
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b), axis=-1), _dot(a, b)))


def _transverse(v, axis):
    v = _unit(v)
    transverse = v - _dot(v, axis)[..., None] * axis
    if np.any(np.linalg.norm(transverse, axis=-1) < 1e-7):
        raise ValueError("edge direction parallel to length axis")
    return _unit(transverse)


def _peak(values, first, limit, *, low=False, sites=None):
    if not np.isfinite(values).all():
        raise ValueError("nonfinite measurement")
    bad = values < limit if low else values > limit
    index = values.argmin() if low else values.argmax()
    pos = np.unravel_index(index, values.shape)
    result = dict(value=float(values[pos]), tick=first + int(pos[0]), limit=limit,
                  spans=_spans(bad.reshape(len(values), -1).any(axis=1), first))
    if sites is not None:
        result["site"] = sites[pos[1]]
    return result


def _report(**metrics):
    return dict(clear=not any(m["spans"] for m in metrics.values()), **metrics)


def grip(ticks, *, first, count, elbow, wrist, palm, handle, index, little,
         tip, edge, aim, edge_goal, floor, up, order, min_order, max_bend,
         max_gap, max_aim, max_edge, min_height):
    """One uninterrupted hold of a straight weapon, in one space and unit.

    Palm is the intended centre of the grasp tracked on the hand. Handle is
    the matching point tracked on the prop. Edge and edge_goal are vectors.
    """
    _interval(ticks, first, count)
    if not isinstance(order, str) or order not in ("forward", "reverse"):
        raise ValueError("declare forward or reverse finger order")
    separation = _limit(min_order)
    if not separation:
        raise ValueError("use a positive finger spacing")
    bend, direction, roll = map(_limit, (max_bend, max_aim, max_edge))
    if max(bend, direction, roll) > 180:
        raise ValueError("angular limits must be in degrees from 0 to 180")
    elbow, wrist, palm, handle, index, little, tip, edge, aim, edge_goal, floor, up = _points(
        (count,), elbow, wrist, palm, handle, index, little, tip, edge, aim, edge_goal, floor, up)
    shaft = _unit(tip - handle)
    target = _unit(aim)
    spacing = _dot(index - little, shaft) * (1 if order == "forward" else -1)
    hand_angle = _angle(_unit(wrist - elbow), _unit(palm - wrist))
    edge_angle = _angle(_transverse(edge, shaft), _transverse(edge_goal, target))
    return _report(
        gap=_peak(np.linalg.norm(handle - palm, axis=-1), first, _limit(max_gap)),
        bend_deg=_peak(hand_angle, first, bend),
        order=_peak(spacing, first, separation, low=True),
        aim_deg=_peak(_angle(shaft, target), first, direction),
        edge_deg=_peak(edge_angle, first, roll),
        height=_peak(_dot(tip - floor, _unit(up)), first, _limit(min_height), low=True))


def _sites(ticks, first, count, sites):
    _interval(ticks, first, count)
    if (not isinstance(sites, (list, tuple)) or not sites
            or any(not isinstance(s, str) or not s.strip() for s in sites)
            or len(set(sites)) != len(sites)):
        raise ValueError("declare a fixed list of distinct site names")
    return count, len(sites)


def layer(ticks, *, first, count, sites, inner, outer, normal, min_gap, max_gap, max_slide):
    """Paired surface points, outward reference directions and permitted distances."""
    shape = _sites(ticks, first, count, sites)
    a, b, n = _points(shape, inner, outer, normal)
    lo, hi, slip = map(_limit, (min_gap, max_gap, max_slide))
    if hi < lo:
        raise ValueError("outer gap must cover the required minimum")
    n = _unit(n)
    depth = _dot(b - a, n)
    slide = np.linalg.norm(b - a - depth[..., None] * n, axis=-1)
    return _report(inside=_peak(depth, first, lo, low=True, sites=sites),
                   outside=_peak(depth, first, hi, sites=sites),
                   slide=_peak(slide, first, slip, sites=sites))


def patches(ticks, *, first, count, sites, quads, normal, min_area):
    """Signed projected triangle area for the 0,1,3 and 1,2,3 split of each quad."""
    shape = _sites(ticks, first, count, sites)
    q, = _points((*shape, 4), quads)
    n, = _points(shape, normal)
    limit = _limit(min_area)
    if not limit:
        raise ValueError("use a positive projected area floor")
    axis = _unit(n)
    a, b, c, d = np.moveaxis(q, 2, 0)
    left = _dot(np.cross(b - a, d - a), axis)
    right = _dot(np.cross(d - c, b - c), axis)
    return _report(area=_peak(.5 * np.minimum(left, right), first, limit,
                              low=True, sites=sites))


def joins(ticks, *, first, count, sites, parent, child, max_gap):
    """Distance between matching attachment points, including transverse separation."""
    shape = _sites(ticks, first, count, sites)
    a, b = _points(shape, parent, child)
    return _report(gap=_peak(np.linalg.norm(b - a, axis=-1), first,
                             _limit(max_gap), sites=sites))
