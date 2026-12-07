"""CSV loading for trial data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .trials import REQUIRED_COLUMNS, ensure_condition


def load_trials(paths: list[str | Path]) -> pd.DataFrame:
    """Load one or more CSV files or directories of CSV files.

    Args:
        paths: Files or directories. A directory contributes its *.csv files,
            sorted by name, non-recursively. Files are concatenated in order.

    Returns:
        A concatenated DataFrame with a condition column ensured.

    Raises:
        FileNotFoundError: If a path does not exist.
        ValueError: If a file is empty or missing required columns.
    """
    frames: list[pd.DataFrame] = []
    for p in paths:
        path = Path(p)
        if not path.exists():
            raise FileNotFoundError(f"path does not exist: {path}")
        if path.is_dir():
            files = sorted(path.glob("*.csv"))
        else:
            files = [path]
        for f in files:
            try:
                df = pd.read_csv(f, encoding="utf-8-sig", dtype=str)
            except UnicodeDecodeError as e:
                raise ValueError(f"{f} is not valid UTF-8: {e}") from e
            if df.empty:
                raise ValueError(f"{f} is empty")
            missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
            if missing:
                raise ValueError(f"{f} is missing required columns: {missing}")
            df["_source_file"] = str(f)
            df["_source_line"] = range(2, len(df) + 2)
            frames.append(df)
    if not frames:
        raise ValueError("no CSV files found")
    combined = pd.concat(frames, ignore_index=True)
    return ensure_condition(combined)
