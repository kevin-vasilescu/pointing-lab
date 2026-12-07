"""Validation of trial DataFrames with friendly error messages."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .trials import (
    is_finite_nonneg,
    is_finite_positive,
    is_positive_int,
    numeric_or_none,
    parse_hit,
)


def validate_trials(df: pd.DataFrame, source: str = "input") -> list[str]:
    """Validate a trial DataFrame, returning a list of problem messages.

    Args:
        df: The trial DataFrame to validate.
        source: A label for the data source (used in error messages).

    Returns:
        A list of human-readable problem descriptions. Empty means valid.
    """
    problems: list[str] = []
    for idx, row in df.iterrows():
        line = row.get("_source_line", idx + 2)
        loc = f"{source} line {line}"
        for col in ("participant", "device"):
            if not str(row[col]).strip():
                problems.append(f"{loc}: {col} is empty")
        for col in ("amplitude", "width"):
            if not is_finite_positive(row[col]):
                problems.append(f"{loc}: {col} must be a finite number > 0")
        if not is_finite_nonneg(row["movement_time_ms"]):
            problems.append(
                f"{loc}: movement_time_ms must be a finite number >= 0"
            )
        for col in ("block", "trial"):
            if not is_positive_int(row[col]):
                problems.append(f"{loc}: {col} must be an integer >= 1")
        for col in (
            "start_x",
            "start_y",
            "target_x",
            "target_y",
            "hit_x",
            "hit_y",
        ):
            if numeric_or_none(row[col]) is None:
                problems.append(f"{loc}: {col} must be a finite number")
        try:
            parse_hit(row["hit"])
        except ValueError:
            problems.append(f"{loc}: hit must be 0/1/true/false")
    return problems
