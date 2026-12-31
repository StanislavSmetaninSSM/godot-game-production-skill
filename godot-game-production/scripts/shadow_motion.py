"""Check an isolated moving shadow band against a matched no-cast capture.

Requires NumPy. Luma arrays are [frame, row, column] in display units 0..255.
Input edge coordinates use pixel centres 0..width-1, one left/right pair per
frame, independently projected from geometry. A stable result concerns this
strip and this temporal and spatial sampling only.
"""
import numpy as np


def measure_strip(*, ticks, shadow, clear, edges, jitter_px=1.0, peak_px=1.8,
                  offset_px=3.0, flash=12.0, min_contrast=.12):
    """Return motion error and flash metrics. Reject inadequate evidence."""
    t = np.asarray(ticks)
    a, b, goal = [np.asarray(v, dtype=float) for v in (shadow, clear, edges)]
    limits = (jitter_px, peak_px, offset_px, flash, min_contrast)
    if not all(np.isfinite(v) and v > 0 for v in limits) or min_contrast >= 1:
        raise ValueError("invalid limits")
    if a.shape != b.shape or a.ndim != 3:
        raise ValueError("expected two matched luminance stacks")
    n, h, w = a.shape
    if n < 24 or h < 2 or w < 16 or goal.shape != (n, 2):
        raise ValueError("insufficient strip or projection")
    if (t.shape != (n,) or t.dtype.kind not in 'iu' or int(t[0]) < 0
            or any(int(v) != int(t[0])+i for i, v in enumerate(t))):
        raise ValueError("need consecutive integer frames")
    if not all(np.isfinite(v).all() for v in (a, b, goal)):
        raise ValueError("non-finite evidence")
    if a.min() < 0 or a.max() > 255 or b.min() < 8 or b.max() > 255:
        raise ValueError("invalid luminance or underexposed control")
    if goal.min() < 2 or goal.max() > w-3 or (goal[:, 1]-goal[:, 0]).min() < 5:
        raise ValueError("projected band not isolated inside strip")
    if np.ptp(goal.mean(axis=1)) < 6:
        raise ValueError("projection is stationary or too short")

    # Locate each edge without snapping to a pixel or averaging across rows.
    contrast = (b-a)/b
    peak = np.max(contrast, axis=2)
    if peak.min() < min_contrast:
        raise ValueError("insufficient contrast or missing shadow")
    level = .5*peak
    mask = contrast >= level[:, :, None]
    if (mask[:, :, 0].any() or mask[:, :, -1].any() or
            (np.count_nonzero(np.diff(mask, axis=2), axis=2) != 2).any()):
        raise ValueError("clipped band or multiple crossings")

    def crossing(values):
        k = np.argmax(values >= level[:, :, None], axis=2)
        q = np.take_along_axis(values, np.stack((k-1, k), axis=2), axis=2)
        return k-1+(level-q[:, :, 0])/(q[:, :, 1]-q[:, :, 0])

    found = np.stack((crossing(contrast), w-1-crossing(contrast[:, :, ::-1])), axis=2)
    span = np.ptp(found.mean(axis=(1, 2)))
    if span < 3:
        raise ValueError("shadow did not travel")
    residual = found-goal[:, None, :]
    # Remove the predicted motion, including a change of direction, before
    # checking the single-frame departure from its two neighbours.
    jitter = np.abs(np.diff(residual, n=2, axis=0))*.5
    p95, worst = float(np.percentile(jitter, 95)), float(jitter.max())
    bias = float(np.abs(residual).max())
    pulse = max(float(np.abs(np.diff(im.mean(axis=(1, 2)), n=2)).max())*.5
                for im in (a, b))
    return dict(stable=p95 <= jitter_px and worst <= peak_px and
                bias <= offset_px and pulse <= flash,
                frames=n, travel_px=float(span), min_contrast=float(peak.min()),
                p95_jitter_px=p95, max_jitter_px=worst, max_offset_px=bias,
                max_flash=pulse, worst_tick=int(t[1+jitter.max(axis=(1, 2)).argmax()]))
