"""Fitts' law index of difficulty and movement-time prediction."""

from __future__ import annotations

import math


def fitts_id(amplitude: float, width: float, formulation: str = "shannon") -> float:
    """Compute the index of difficulty (ID) in bits.

    Args:
        amplitude: Movement amplitude A in pixels; must be > 0.
        width: Target width W in pixels; must be > 0.
        formulation: One of "shannon", "welford", or "fitts".

    Returns:
        The index of difficulty in bits.

    Raises:
        ValueError: If amplitude or width is not positive, the formulation is
            unknown, or the fitts formulation is used with 2A/W <= 1.
    """
    if amplitude <= 0:
        raise ValueError("amplitude must be > 0")
    if width <= 0:
        raise ValueError("width must be > 0")
    ratio = amplitude / width
    if formulation == "shannon":
        return math.log2(ratio + 1)
    if formulation == "welford":
        return math.log2(ratio + 0.5)
    if formulation == "fitts":
        if 2 * ratio <= 1:
            raise ValueError(
                "fitts formulation requires 2A/W > 1; use shannon instead"
            )
        return math.log2(2 * ratio)
    raise ValueError(
        f"unknown formulation: {formulation!r}; use shannon, welford, or fitts"
    )


def predict_mt(a: float, b: float, index_of_difficulty: float) -> float:
    """Predict movement time in seconds from a Fitts regression.

    Args:
        a: Regression intercept in seconds.
        b: Regression slope in seconds per bit.
        index_of_difficulty: Index of difficulty in bits.

    Returns:
        Predicted movement time in seconds.
    """
    return a + b * index_of_difficulty
