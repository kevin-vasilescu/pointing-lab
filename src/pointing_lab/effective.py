"""Trial geometry and effective width, ID, and throughput calculations."""

from __future__ import annotations

import math
from typing import Sequence


def trial_geometry(
    start: tuple[float, float],
    target: tuple[float, float],
    hit: tuple[float, float],
) -> dict[str, float] | None:
    """Compute task-axis geometry for a single trial.

    Args:
        start: The (x, y) start point.
        target: The (x, y) target center.
        hit: The (x, y) selection point.

    Returns:
        A dict with keys "a" (projected movement distance), "dx" (signed
        selection error along the axis), and "r" (miss distance), or None if
        the start-target distance is below 1e-12.
    """
    dx = target[0] - start[0]
    dy = target[1] - start[1]
    length = math.hypot(dx, dy)
    if length < 1e-12:
        return None
    ux, uy = dx / length, dy / length
    hx, hy = hit[0] - start[0], hit[1] - start[1]
    a = hx * ux + hy * uy
    dx_err = (hit[0] - target[0]) * ux + (hit[1] - target[1]) * uy
    r = math.hypot(hit[0] - target[0], hit[1] - target[1])
    return {"a": a, "dx": dx_err, "r": r}


def sample_sd(values: Sequence[float]) -> float:
    """Sample standard deviation with ddof=1."""
    n = len(values)
    if n < 2:
        raise ValueError("need at least 2 values")
    mean = sum(values) / n
    return math.sqrt(sum((x - mean) ** 2 for x in values) / (n - 1))


def effective_width(dxs: Sequence[float], coefficient: float = 4.133) -> float:
    """Effective width We = coefficient * sample SD of dx.

    Args:
        dxs: Signed selection errors along the task axis.
        coefficient: The effective-width multiplier (default 4.133).

    Returns:
        The effective width in pixels.

    Raises:
        ValueError: If fewer than 2 values are given.
    """
    return coefficient * sample_sd(dxs)


def effective_id(de: float, we: float) -> float | None:
    """Effective index of difficulty IDe = log2(De / We + 1).

    Args:
        de: Effective distance (mean projected movement distance).
        we: Effective width.

    Returns:
        IDe in bits, or None if We <= 0 or De <= 0.
    """
    if we <= 0 or de <= 0:
        return None
    return math.log2(de / we + 1)


def throughput(ide: float | None, mt_seconds: float) -> float | None:
    """Throughput TP = IDe / MT in bits per second.

    Args:
        ide: Effective index of difficulty, or None.
        mt_seconds: Movement time in seconds; must be > 0.

    Returns:
        Throughput in bits per second, or None if IDe is None or MT <= 0.
    """
    if ide is None or mt_seconds <= 0:
        return None
    return ide / mt_seconds
