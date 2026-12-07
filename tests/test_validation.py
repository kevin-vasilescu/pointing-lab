"""Tests for trial validation."""

import pandas as pd

from pointing_lab.validation import validate_trials


def _row(**overrides: object) -> dict[str, object]:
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
    }
    row.update(overrides)
    return row


def test_valid_row() -> None:
    df = pd.DataFrame([_row()])
    assert validate_trials(df) == []


def test_empty_participant() -> None:
    df = pd.DataFrame([_row(participant=" ")])
    problems = validate_trials(df)
    assert any("participant is empty" in p for p in problems)


def test_negative_amplitude() -> None:
    df = pd.DataFrame([_row(amplitude=-1)])
    problems = validate_trials(df)
    assert any("amplitude" in p for p in problems)


def test_bad_hit_flag() -> None:
    df = pd.DataFrame([_row(hit="maybe")])
    problems = validate_trials(df)
    assert any("hit" in p for p in problems)


def test_negative_movement_time() -> None:
    df = pd.DataFrame([_row(movement_time_ms=-1)])
    problems = validate_trials(df)
    assert any("movement_time_ms" in p for p in problems)
