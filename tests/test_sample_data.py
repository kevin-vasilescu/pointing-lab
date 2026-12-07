"""Tests for the sample-data generator."""

from pathlib import Path

from pointing_lab.sample_data import generate_sample


def test_deterministic(tmp_path: Path) -> None:
    d1 = tmp_path / "a"
    d2 = tmp_path / "b"
    generate_sample(2, 1, 42, d1)
    generate_sample(2, 1, 42, d2)
    for f in d1.glob("*.csv"):
        assert f.read_bytes() == (d2 / f.name).read_bytes()


def test_creates_files(tmp_path: Path) -> None:
    d = tmp_path / "out"
    generate_sample(3, 1, 42, d)
    files = sorted(d.glob("*.csv"))
    assert len(files) == 3
    assert files[0].name == "p01.csv"
