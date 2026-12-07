"""Tests for effective width, ID, throughput, and trial geometry."""

import math

import pytest

from pointing_lab.effective import (
    effective_id,
    effective_width,
    sample_sd,
    throughput,
    trial_geometry,
)


def test_geometry_axis() -> None:
    g = trial_geometry((0, 0), (30, 40), (33, 44))
    assert g is not None
    assert abs(g["a"] - 55) < 1e-9
    assert abs(g["dx"] - 5) < 1e-9
    assert abs(g["r"] - 5) < 1e-9


def test_geometry_perpendicular() -> None:
    g = trial_geometry((0, 0), (30, 40), (22, 46))
    assert g is not None
    assert abs(g["a"] - 50) < 1e-9
    assert abs(g["dx"]) < 1e-9
    assert abs(g["r"] - 10) < 1e-9


def test_geometry_zero_length() -> None:
    assert trial_geometry((0, 0), (0, 0), (1, 1)) is None


def test_effective_width() -> None:
    assert abs(effective_width([-1, 0, 1], 4.133) - 4.133) < 1e-9
    assert abs(sample_sd([-1, 0, 1]) - 1) < 1e-9


def test_effective_id() -> None:
    assert abs(effective_id(28.931, 4.133) - 3) < 1e-9
    assert effective_id(10, 0) is None
    assert effective_id(0, 10) is None


def test_throughput() -> None:
    assert abs(throughput(3, 0.6) - 5) < 1e-9
    assert throughput(None, 0.6) is None
    assert throughput(3, 0) is None


def test_example_3b() -> None:
    geoms = [
        trial_geometry((0, 0), (30, 40), h)
        for h in [(33, 44), (22, 46), (27, 36)]
    ]
    dxs = [g["dx"] for g in geoms if g]
    we = effective_width(dxs)
    de = sum(g["a"] for g in geoms if g) / 3
    ide = effective_id(de, we)
    assert ide is not None
    assert abs(ide - 1.7738) < 1e-3
    tp = throughput(ide, 0.5)
    assert tp is not None
    assert abs(tp - 3.5476) < 2e-3
