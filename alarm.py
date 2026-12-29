"""Decision stage adapted from ChakraGuard v1. No model or image I/O."""

from numbers import Integral

import cv2
import numpy as np

from review import load


def _positive(value):
    if isinstance(value, bool) or not isinstance(value, Integral) or value < 1:
        raise ValueError("Expected a positive integer")
    return int(value)


def regions(p, tau, min_area):
    """Return (area, peak, (left, top, width, height)) per qualifying region."""
    p = np.asarray(p)
    if (
        p.ndim != 2
        or not p.size
        or p.dtype.kind != "f"
        or not np.isfinite(p).all()
        or p.min() < 0
        or p.max() > 1
    ):
        raise ValueError("Expected a nonempty finite 2D probability map")
    if not 0 <= tau <= 1:
        raise ValueError("Invalid peak threshold")
    min_area = _positive(min_area)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(
        (p > 0.5).astype(np.uint8), connectivity=8
    )
    result = []
    for i in range(1, n):
        x, y, w, h, area = map(int, stats[i])
        if area < min_area:
            continue
        window = np.s_[y : y + h, x : x + w]
        peak = float(p[window][labels[window] == i].max())
        if peak >= tau:
            result.append((area, peak, (x, y, w, h)))
    return result


def streaks(hits, persist=1):
    """Call once per uninterrupted sequence. Any miss clears the streak."""
    required = _positive(persist)
    run = 0
    for hit in hits:
        run = run + 1 if hit else 0
        yield run >= required


def summarize(maps, *, grid, seed=None, persist=1):
    """Count alarm-positive frames in one ordered stream, without saving maps.

    grid='card' requires the documented square grid. 'native' uses supplied
    maps as-is, assuming the caller already restored frame resolution.
    """
    data = load()
    size = data["size"]
    key = str(data["chosen_seed"] if seed is None else seed)
    if grid not in ("card", "native") or key not in data["per_seed"]:
        raise ValueError("Specify card or native and a recorded seed")
    rule = data["per_seed"][key]

    def hits():
        for p in maps:
            if grid == "card" and np.shape(p) != (size, size):
                raise ValueError("Unexpected probability grid for the model card")
            yield bool(regions(p, rule["tau"], rule["area"]))

    total = alarms = 0
    for flag in streaks(hits(), persist):
        total += 1
        alarms += int(flag)
    return {
        "seed": int(key),
        "grid": grid,
        "persist": int(persist),
        "frames": total,
        "alarm_frames": alarms,
    }
