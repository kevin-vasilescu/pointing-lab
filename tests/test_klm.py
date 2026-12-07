"""Tests for the KLM module."""

import pytest

from pointing_lab.klm import klm_compare, klm_time, parse_klm


def test_parse_and_time() -> None:
    res = klm_time("M 4K P 2B")
    assert abs(res["total"] - 3.77) < 1e-9
    assert res["operators"]["M"]["count"] == 1
    assert res["operators"]["K"]["count"] == 4
    assert res["operators"]["P"]["count"] == 1
    assert res["operators"]["B"]["count"] == 2
    assert abs(res["categories"]["mental"] - 1.35) < 1e-9
    assert abs(res["categories"]["physical"] - 2.42) < 1e-9


def test_klm_override() -> None:
    res = klm_time("M 4K P 2B", {"K": 0.2})
    assert abs(res["total"] - 3.45) < 1e-9


def test_klm_system_response() -> None:
    res = klm_time("M 4K R:2.5 P 2B")
    assert abs(res["total"] - 6.27) < 1e-9
    assert abs(res["categories"]["system"] - 2.5) < 1e-9


def test_klm_compare() -> None:
    res = klm_compare("M 2K", "M P 2B M P 2B")
    assert abs(res["delta"] - 3.39) < 1e-9
    assert abs(res["percent_change"] - 177.49) < 0.01


def test_klm_errors() -> None:
    for bad in ["", "BB", "X", "0K", "K2", "4 K", "R", "R:-1"]:
        with pytest.raises(ValueError):
            parse_klm(bad)
