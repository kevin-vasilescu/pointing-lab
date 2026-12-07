"""Tests for Fitts' law ID and prediction."""

import math

import pytest

from pointing_lab.fitts import fitts_id, predict_mt


def test_shannon_ids() -> None:
    assert fitts_id(3, 1) == 2
    assert fitts_id(7, 1) == 3
    assert fitts_id(15, 1) == 4
    assert fitts_id(1, 1) == 1


def test_welford_and_fitts() -> None:
    assert abs(fitts_id(7, 1, "welford") - math.log2(7.5)) < 1e-9
    assert abs(fitts_id(7, 1, "fitts") - math.log2(14)) < 1e-9


def test_fitts_requires_positive_ratio() -> None:
    with pytest.raises(ValueError):
        fitts_id(10, 20, "fitts")


def test_predict_mt() -> None:
    assert predict_mt(0.2, 0.1, 3) == 0.5
    assert predict_mt(0.2, 0.1, 2) == 0.4
    assert predict_mt(0.2, 0.1, 4) == 0.6


def test_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        fitts_id(0, 1)
    with pytest.raises(ValueError):
        fitts_id(1, 0)
    with pytest.raises(ValueError):
        fitts_id(1, 1, "bogus")
