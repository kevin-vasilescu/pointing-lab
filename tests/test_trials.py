"""Tests for trial cleaning and cell aggregation."""

import pandas as pd
import pytest

from pointing_lab.config import Config
from pointing_lab.trials import clean_trials, make_cells


def _base_row(**overrides: object) -> dict[str, object]:
    row = {
        "participant": "p1",
        "device": "mouse",
        "amplitude": 100.0,
        "width": 20.0,
        "block": 1,
        "trial": 1,
        "start_x": 0.0,
        "start_y": 0.0,
        "target_x": 100.0,
        "target_y": 0.0,
        "hit_x": 100.0,
        "hit_y": 0.0,
        "movement_time_ms": 500.0,
        "hit": 1,
        "condition": "A100W20",
    }
    row.update(overrides)
    return row


def test_zero_length_dropped() -> None:
    df = pd.DataFrame([_base_row(target_x=0.0), _base_row(trial=2)])
    cleaned, counters = clean_trials(df, Config())
    assert counters["zero_length"] == 1
    assert len(cleaned) == 1


def test_timeout_dropped() -> None:
    df = pd.DataFrame(
        [_base_row(movement_time_ms=10000.0), _base_row(trial=2, movement_time_ms=10000.1)]
    )
    cleaned, counters = clean_trials(df, Config())
    assert counters["timeouts"] == 1
    assert len(cleaned) == 1


def test_outlier_dropped() -> None:
    df = pd.DataFrame(
        [_base_row(hit_x=140.0), _base_row(trial=2, hit_x=140.0001)]
    )
    cleaned, counters = clean_trials(df, Config())
    assert counters["outliers"] == 1
    assert len(cleaned) == 1


def test_duplicate_dropped() -> None:
    df = pd.DataFrame([_base_row(), _base_row()])
    cleaned, counters = clean_trials(df, Config())
    assert counters["duplicates"] == 1
    assert len(cleaned) == 1


def test_cells_min_trials() -> None:
    rows = [_base_row(trial=i + 1) for i in range(3)]
    df = pd.DataFrame(rows)
    cells = make_cells(clean_trials(df, Config())[0], Config())
    assert len(cells) == 1
    assert cells.iloc[0]["n"] == 3


def test_cells_min_trials_drops() -> None:
    rows = [_base_row(trial=i + 1) for i in range(2)]
    df = pd.DataFrame(rows)
    cells = make_cells(clean_trials(df, Config())[0], Config(min_trials=3))
    assert cells.empty
