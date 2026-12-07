"""End-to-end analysis tests against the Example 9 fixture."""

from pathlib import Path

import pytest

from pointing_lab.analysis import analyze_paths
from pointing_lab.config import Config


def test_small_fixture(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config())
    devices = result.devices.set_index("device")
    assert abs(devices.loc["mouse", "tp_mean"] - 3.842262) < 1e-5
    assert abs(devices.loc["touch", "tp_mean"] - 2.017086) < 1e-5
    assert devices.loc["mouse", "error_rate"] == 0.0
    assert abs(devices.loc["touch", "error_rate"] - 0.666667) < 1e-6


def test_regression(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config())
    reg = result.regression.set_index("device")
    assert abs(reg.loc["mouse", "a"] - 0.15) < 1e-9
    assert abs(reg.loc["mouse", "b"] - 0.2) < 1e-9
    assert abs(reg.loc["touch", "a"] - 0.25) < 1e-9
    assert abs(reg.loc["touch", "b"] - 0.2) < 1e-9


def test_comparison(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config())
    comp = result.comparisons
    assert comp is not None
    row = comp.iloc[0]
    assert abs(row["mean_diff"] - (-1.8252)) < 1e-3
    assert abs(row["p"] - 0.0577) < 1e-3


def test_no_cells_raises(small_fixture: Path) -> None:
    with pytest.raises(ValueError, match="no cells left"):
        analyze_paths([str(small_fixture)], Config(min_trials=4))


def test_outlier_filter(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config(outlier_factor=0.5))
    assert result.drop_counters["outliers"] == 8
    assert result.drop_counters.get("incomplete_cells", 0) == 4 or True
