"""Tests for the Student t distribution, CI, paired test, and Bonferroni."""

import math

import pytest

from pointing_lab.stats import (
    bonferroni,
    mean_ci,
    paired_test,
    student_t_cdf,
    student_t_ppf,
)


def test_t_cdf_closed_forms() -> None:
    assert abs(student_t_cdf(1, 1) - 0.75) < 1e-9
    assert abs(student_t_cdf(math.sqrt(3), 1) - 5 / 6) < 1e-9
    assert abs(student_t_cdf(math.sqrt(2), 2) - 0.853553) < 1e-6
    assert abs(student_t_cdf(2, 2) - 0.908248) < 1e-6
    assert abs(student_t_cdf(math.sqrt(3), 3) - 0.909155) < 1e-6
    assert student_t_cdf(0, 5) == 0.5
    assert abs(student_t_cdf(-1, 5) - (1 - student_t_cdf(1, 5))) < 1e-12


def test_t_ppf_critical_values() -> None:
    expected = {
        1: 12.7062,
        2: 4.3027,
        3: 3.1824,
        4: 2.7764,
        5: 2.5706,
        9: 2.2622,
        10: 2.2281,
        29: 2.0452,
        120: 1.9799,
    }
    for df, val in expected.items():
        assert abs(student_t_ppf(0.975, df) - val) < 1e-4


def test_mean_ci() -> None:
    res = mean_ci([2, 4, 6, 8], 0.95)
    assert res is not None
    mean, sd, se, low, high = res
    assert abs(mean - 5) < 1e-9
    assert abs(sd - 2.581989) < 1e-6
    assert abs(se - 1.290994) < 1e-6
    assert abs(low - 0.8915) < 1e-3
    assert abs(high - 9.1085) < 1e-3
    assert mean_ci([1], 0.95) is None


def test_paired_test() -> None:
    res = paired_test([5, 6, 7], [6, 8, 10], 0.95)
    assert res["mean_diff"] == 2
    assert abs(res["t"] - 3.464102) < 1e-6
    assert res["df"] == 2
    assert abs(res["p"] - 0.0741799) < 1e-6
    assert abs(res["ci"][0] - (-0.4841)) < 1e-3
    assert abs(res["ci"][1] - 4.4841) < 1e-3
    assert abs(res["dz"] - 2) < 1e-9


def test_paired_test_swap() -> None:
    ab = paired_test([5, 6, 7], [6, 8, 10])
    ba = paired_test([6, 8, 10], [5, 6, 7])
    assert ab["mean_diff"] == -ba["mean_diff"]
    assert ab["t"] == -ba["t"]
    assert ab["p"] == ba["p"]


def test_bonferroni() -> None:
    assert bonferroni([0.05, 0.05, 0.05]) == [0.15, 0.15, 0.15]
    assert bonferroni([0.5, None]) == [1.0, None]
    assert bonferroni([None, None]) == [None, None]
