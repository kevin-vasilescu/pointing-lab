"""Trial cleaning and cell aggregation."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

from .config import Config
from .effective import effective_id, throughput, trial_geometry
from .fitts import fitts_id

REQUIRED_COLUMNS = [
    "participant",
    "device",
    "amplitude",
    "width",
    "block",
    "trial",
    "start_x",
    "start_y",
    "target_x",
    "target_y",
    "hit_x",
    "hit_y",
    "movement_time_ms",
    "hit",
]


def clean_trials(
    df: pd.DataFrame, config: Config
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Clean trials: drop duplicates, zero-length, timeouts, and outliers.

    Args:
        df: Raw trial DataFrame with the required columns.
        config: Analysis configuration.

    Returns:
        A tuple of (cleaned DataFrame, drop counters dict).
    """
    counters = {
        "duplicates": 0,
        "zero_length": 0,
        "timeouts": 0,
        "outliers": 0,
    }
    key_cols = ["participant", "device", "condition", "block", "trial"]
    before = len(df)
    df = df.drop_duplicates(subset=key_cols, keep="first").reset_index(drop=True)
    counters["duplicates"] = before - len(df)

    geom = [
        trial_geometry(
            (r["start_x"], r["start_y"]),
            (r["target_x"], r["target_y"]),
            (r["hit_x"], r["hit_y"]),
        )
        for r in df.to_dict("records")
    ]
    df = df.assign(
        _a=[g["a"] if g else math.nan for g in geom],
        _dx=[g["dx"] if g else math.nan for g in geom],
        _r=[g["r"] if g else math.nan for g in geom],
    )

    mask_zero = df["_a"].isna()
    counters["zero_length"] = int(mask_zero.sum())
    df = df[~mask_zero]

    mask_timeout = df["movement_time_ms"] > config.max_mt_ms
    counters["timeouts"] = int(mask_timeout.sum())
    df = df[~mask_timeout]

    if config.outlier_factor is not None:
        limit = config.outlier_factor * df["width"] + 1e-9
        mask_out = df["_r"] > limit
        counters["outliers"] = int(mask_out.sum())
        df = df[~mask_out]

    return df.reset_index(drop=True), counters


def make_cells(df: pd.DataFrame, config: Config) -> pd.DataFrame:
    """Aggregate cleaned trials into cells and compute cell metrics.

    Args:
        df: Cleaned trial DataFrame.
        config: Analysis configuration.

    Returns:
        A DataFrame of cell metrics, one row per (participant, device, condition).
    """
    grouped = df.groupby(["participant", "device", "condition"], sort=True)
    cells = grouped.agg(
        n=("hit", "size"),
        hits=("hit", "sum"),
        de=("_a", "mean"),
        dx_sd=("_dx", lambda x: float(x.std(ddof=1)) if len(x) >= 2 else math.nan),
        mt_mean_ms=("movement_time_ms", "mean"),
        mt_sd_ms=(
            "movement_time_ms",
            lambda x: float(x.std(ddof=1)) if len(x) >= 2 else math.nan,
        ),
        amplitude=("amplitude", "mean"),
        width=("width", "mean"),
    ).reset_index()
    cells = cells[cells["n"] >= config.min_trials].reset_index(drop=True)
    cells["we"] = config.ew_coefficient * cells["dx_sd"]
    cells["ide"] = [
        effective_id(de, we) if we > 0 and de > 0 else None
        for de, we in zip(cells["de"], cells["we"])
    ]
    cells["mt_s"] = cells["mt_mean_ms"] / 1000
    cells["tp"] = [
        throughput(ide, mt_s) if ide is not None else None
        for ide, mt_s in zip(cells["ide"], cells["mt_s"])
    ]
    cells["error_rate"] = (cells["n"] - cells["hits"]) / cells["n"]
    cells["nominal_id"] = [
        fitts_id(a, w, config.formulation)
        for a, w in zip(cells["amplitude"], cells["width"])
    ]
    return cells


def trial_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Return trial rows as a list of dicts for reporting."""
    return df.to_dict("records")


def has_required_columns(df: pd.DataFrame) -> list[str]:
    """Return the list of required columns missing from df."""
    return [c for c in REQUIRED_COLUMNS if c not in df.columns]


def ensure_condition(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure the condition column exists, deriving it from amplitude and width."""
    if "condition" not in df.columns:
        df = df.copy()
        df["condition"] = [
            f"A{a:.2f}xW{w:.2f}" for a, w in zip(df["amplitude"], df["width"])
        ]
    return df


def parse_hit(value: Any) -> int:
    """Parse a hit flag as 0 or 1, accepting 0/1/true/false case-insensitively."""
    if isinstance(value, bool):
        return int(value)
    s = str(value).strip().lower()
    if s in ("1", "true"):
        return 1
    if s in ("0", "false"):
        return 0
    raise ValueError(f"invalid hit flag: {value!r}")


def numeric_or_none(value: Any) -> float | None:
    """Coerce a value to float, returning None for NaN/inf."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(v) or math.isinf(v):
        return None
    return v


def is_finite_positive(value: Any) -> bool:
    """Return True if value is a finite number > 0."""
    v = numeric_or_none(value)
    return v is not None and v > 0


def is_finite_nonneg(value: Any) -> bool:
    """Return True if value is a finite number >= 0."""
    v = numeric_or_none(value)
    return v is not None and v >= 0


def is_positive_int(value: Any) -> bool:
    """Return True if value is an integer >= 1."""
    try:
        v = int(value)
    except (TypeError, ValueError):
        return False
    return v >= 1 and float(value) == v


__all__ = [
    "REQUIRED_COLUMNS",
    "clean_trials",
    "make_cells",
    "trial_records",
    "has_required_columns",
    "ensure_condition",
    "parse_hit",
    "numeric_or_none",
    "is_finite_positive",
    "is_finite_nonneg",
    "is_positive_int",
]
