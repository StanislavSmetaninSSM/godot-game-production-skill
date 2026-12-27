"""Measure changes of named body groups after similarity registration in 2D."""
import math


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _point(row, name):
    value = row.get(name)
    if (not isinstance(value, (list, tuple)) or len(value) != 2
            or not all(_number(v) for v in value)):
        raise ValueError(f"missing or invalid {name}")
    return complex(*value)


def _names(seq):
    return (isinstance(seq, (list, tuple)) and bool(seq)
            and all(isinstance(s, str) and s.strip() for s in seq)
            and len(set(seq)) == len(seq))


def inspect_window(rows, anchors, groups, first, last, *, epsilon, max_hold=0):
    """Check every named group in an inclusive interval of zero-indexed rows.

    Express displacements in first-frame pixels using two stable body anchors.
    max_hold counts consecutive sub-threshold transitions. Raise ValueError on
    incomplete data or excessive holds. This cannot judge silhouette or acting.
    """
    if (not isinstance(rows, (tuple, list)) or type(first) is not int or type(last) is not int
            or not 0 <= first < last < len(rows) or type(max_hold) is not int
            or not 0 <= max_hold < last - first or not _number(epsilon) or epsilon <= 0
            or not _names(anchors) or len(anchors) != 2
            or not isinstance(groups, dict) or not _names(list(groups))):
        raise ValueError("invalid observation contract")
    for names in groups.values():
        if not _names(names) or set(names).intersection(anchors):
            raise ValueError("expected body points independent of the anchors")
    stats = {g: dict(changes=0, longest_hold=0, peak_px=0.) for g in groups}
    held = dict.fromkeys(groups, 0)
    previous = {}
    for i in range(first, last + 1):
        row = rows[i]
        if not isinstance(row, dict) or type(row.get('tick')) is not int or row['tick'] != i:
            raise ValueError(f"missing tick {i}")
        origin = _point(row, anchors[0])
        span = _point(row, anchors[1]) - origin
        if not math.isfinite(abs(span)) or abs(span) < 1e-6:
            raise ValueError(f"unusable anchors at {i}")
        if i == first:
            size = abs(span)
        for group, names in groups.items():
            pose = [(_point(row, key) - origin) / span * size for key in names]
            if not all(math.isfinite(abs(p)) for p in pose):
                raise ValueError(f"invalid {group} at {i}")
            if i > first:
                step = max(abs(p - q) for p, q in zip(pose, previous[group]))
                if not math.isfinite(step):
                    raise ValueError(f"invalid step at {i}")
                record = stats[group]
                record['peak_px'] = max(step, record['peak_px'])
                record['changes'] += int(step >= epsilon)
                held[group] = held[group] + 1 if step < epsilon else 0
                record['longest_hold'] = max(held[group], record['longest_hold'])
                if held[group] > max_hold:
                    raise ValueError(f"{group} held through tick {i}")
            previous[group] = pose
    return stats
