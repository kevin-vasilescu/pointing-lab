"""Tests for CSV loading."""

from pathlib import Path

import pytest

from pointing_lab.io import load_trials


def test_load_single_file(small_fixture: Path) -> None:
    df = load_trials([str(small_fixture)])
    assert len(df) == 24
    assert "condition" in df.columns


def test_load_directory(tmp_path: Path, small_fixture: Path) -> None:
    d = tmp_path / "data"
    d.mkdir()
    (d / "a.csv").write_text(small_fixture.read_text(encoding="utf-8"))
    df = load_trials([str(d)])
    assert len(df) == 24


def test_load_missing_path() -> None:
    with pytest.raises(FileNotFoundError):
        load_trials(["/nonexistent/path.csv"])


def test_load_empty_file(tmp_path: Path) -> None:
    f = tmp_path / "empty.csv"
    f.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        load_trials([str(f)])


def test_load_missing_column(tmp_path: Path) -> None:
    f = tmp_path / "bad.csv"
    f.write_text("participant,device\np1,mouse\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_trials([str(f)])
