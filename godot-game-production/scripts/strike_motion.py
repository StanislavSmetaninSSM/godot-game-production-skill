"""Inspect evaluated 3D strike tracks. See references/3d/combat-animation.md."""
import numpy as np

from equipment import _dot, _peak, _points, _report, _unit
from walk_surfaces import _array, _interval, _limit


def _axis(vector):
    value, = _points((), vector)
    return _unit(value)


def profile(ticks, *, first, count, shoulder, elbow, wrist, axis, max_offset):
    """Signed offset of the elbow from the shoulder/wrist midpoint along a
    fixed shot axis. Supply a signed upper bound in the same distance unit.
    Use a short window with constant framing, or points already in shot space.
    """
    _interval(ticks, first, count)
    shoulder, elbow, wrist = _points((count,), shoulder, elbow, wrist)
    _unit(elbow - shoulder)
    _unit(wrist - elbow)
    _unit(wrist - shoulder)
    limit = _array(max_offset)
    if limit.ndim:
        raise ValueError("expected a signed scalar offset limit")
    offset = _dot(elbow - (shoulder + wrist) * .5, _axis(axis))
    return _report(offset=_peak(offset, first, float(limit)))


def exchange(ticks, *, first, count, fps, impact, blade, target, normal, body,
             drive, plant, min_close, min_fraction, min_drive, max_slip, min_open,
             stance=None, min_withdrawal=None):
    """Inspect one driven strike, one plant and a withdrawal in a fixed frame.

    Impact is the tick ending the first contact interval. Blade and target
    follow the same two material sites throughout. Normal points out of the
    target at contact. Plant is a support-local marker.
    Stance is its inclusive tick pair, defaulting to the entire window. All limits are
    action-specific. Set min_withdrawal only for an intended pullback
    in the chosen frame. This measures motion, not intersection or joint safety.
    """
    _interval(ticks, first, count)
    if type(impact) is not int or not first + 2 <= impact < first + count - 1:
        raise ValueError("need two approach intervals and a sample after contact")
    fps, close, fraction, distance, slip, opening = map(
        _limit, (fps, min_close, min_fraction, min_drive, max_slip, min_open))
    if not fps or not close or fraction > 1:
        raise ValueError("require positive rate and closing speed, retention in [0, 1]")
    blade, target, body, plant = _points((count,), blade, target, body, plant)
    i = impact - first
    out = _axis(normal)
    separation = _dot(blade - target, out)
    approach = -np.diff(separation[:i+1]) * fps
    peak = int(approach.argmax())
    if stance is None:
        stance = (first, first+count-1)
    if (not isinstance(stance, (tuple, list)) or len(stance) != 2
            or not all(type(t) is int for t in stance)
            or not first <= stance[0] <= impact <= stance[1] < first+count
            or stance[0] == stance[1]):
        raise ValueError("declare a planted interval covering impact, with at least two poses")
    support = plant[stance[0]-first:stance[1]-first+1]
    drift = np.linalg.norm(support - support[0], axis=1)
    transfer = _dot(body[i] - body[0], _axis(drive))
    away = separation[-1] - separation[i]
    withdrawal = _dot(blade[-1] - blade[i], out)
    departure = _dot(target[i] - target[-1], out)
    if not all(np.isfinite(a).all() for a in (approach, drift, transfer, away, withdrawal, departure)):
        raise ValueError("nonfinite motion measurement")
    # Use a signed speed. A retreat cannot qualify even if its magnitude is large.
    speed = float(approach[-1])
    retention = max(0., speed) / float(approach[peak]) if approach[peak] > 0 else 0.
    issues = []
    if speed < close:
        issues.append("closing")
    if retention < fraction:
        issues.append("retention")
    if transfer < distance:
        issues.append("transfer")
    if drift.max() > slip:
        issues.append("slip")
    if away < opening:
        issues.append("opening")
    if min_withdrawal is not None and withdrawal < _limit(min_withdrawal):
        issues.append("withdrawal")
    return dict(clear=not issues, issues=issues, impact=impact, closing=speed,
                peak_tick=first+peak+1, peak_closing=float(approach[peak]),
                retention=retention, transfer=float(transfer), opening=float(away),
                withdrawal=float(withdrawal), target_departure=float(departure),
                slip=float(drift.max()), slip_tick=stance[0]+int(drift.argmax()))
