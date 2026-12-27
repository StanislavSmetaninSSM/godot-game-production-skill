"""Measure visible details in registered, opaque game frames. See character-art.md."""
from hashlib import sha256


def _require(valid, message):
    if not valid:
        raise ValueError(message)


def _integers(seq, n):
    return isinstance(seq, (tuple, list)) and len(seq) == n and all(type(v) is int for v in seq)


def _bounds(rule, size, label):
    _require(isinstance(rule, dict) and set(rule) == {"box", "color", "tolerance", "pixels", "span"},
             f"{label} incomplete or unknown fields")
    box, color, tol = rule["box"], rule["color"], rule["tolerance"]
    _require(_integers(box, 4) and _integers(color, 3) and min(color) >= 0 and max(color) <= 255
             and type(tol) is int and 0 <= tol < 255, f"{label} malformed region or color")
    x, y, w, h = box
    _require(0 <= x < x+w <= size[0] and 0 <= y < y+h <= size[1], f"{label} outside viewport")
    for key, limit in (("pixels", w*h), ("span", w)):
        interval = rule[key]
        _require(_integers(interval, 2) and 0 <= interval[0] <= interval[1] <= limit
                 and (interval[0] > 0 or interval[1] == 0), f"{label} invalid {key}")
    _require((rule["pixels"][1] == 0) == (rule["span"][1] == 0), f"{label} ambiguous absence")
    return x, y, x+w, y+h


def _measure(im, bounds, rule):
    from PIL import ImageChops
    masks = []
    for channel, center in zip(im.crop(bounds).split(), rule["color"]):
        masks.append(channel.point([255 if abs(i-center) <= rule["tolerance"] else 0
                                    for i in range(256)]))
    mask = ImageChops.darker(ImageChops.darker(masks[0], masks[1]), masks[2])
    extent = mask.getbbox()
    return mask.histogram()[255], extent[2]-extent[0] if extent else 0


def audit(frames, schedule, size, *, unique=True):
    """Check (tick, RGB Pillow image) pairs against an independent per-tick list.

    Return observed extrema. Raise ValueError on invalid observations. Set unique
    to False only if the project independently checks intentional duplicates.
    """
    from PIL import Image
    _require(_integers(size, 2) and min(size) > 0 and type(unique) is bool, "bad size or policy")
    _require(isinstance(schedule, (list, tuple)) and schedule and isinstance(schedule[0], dict)
             and schedule[0] and all(isinstance(k, str) and k.strip() for k in schedule[0]),
             "missing schedule or feature names")
    stats = {name: {"pixels": [size[0]*size[1], 0], "span": [size[0], 0], "present": 0}
             for name in schedule[0]}
    seen = set()
    count = 0
    for tick, im in frames:
        _require(type(tick) is int and tick == count < len(schedule), f"unexpected tick {count}")
        _require(isinstance(im, Image.Image) and im.mode == "RGB" and im.size == tuple(size),
                 f"tick {tick} needs matching RGB capture")
        if unique:
            digest = sha256(im.tobytes()).digest()
            _require(digest not in seen, f"tick {tick} reused image")
            seen.add(digest)
        row = schedule[tick]
        _require(isinstance(row, dict) and row.keys() == stats.keys(), f"tick {tick} feature set")
        regions = []
        for name, rule in row.items():
            label = f"tick {tick} {name}"
            bounds = _bounds(rule, size, label)
            x, y, right, bottom = bounds
            for x0, y0, x1, y1 in regions:
                _require(x >= x1 or x0 >= right or y >= y1 or y0 >= bottom,
                         f"{label} overlapping sample")
            regions.append(bounds)
            pixels, span = _measure(im, bounds, rule)
            for key, observed in (("pixels", pixels), ("span", span)):
                low, high = rule[key]
                _require(low <= observed <= high, f"{label} {key} {observed} outside {low}..{high}")
                ends = stats[name][key]
                ends[0], ends[1] = min(observed, ends[0]), max(observed, ends[1])
            stats[name]["present"] += int(pixels > 0)
        count += 1
    _require(count == len(schedule), f"expected {len(schedule)} frames, got {count}")
    return {"ticks": count, "unique_required": unique, "features": stats}
