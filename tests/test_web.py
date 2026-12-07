"""Tests for the web page generator and shared vectors."""

from pathlib import Path

from pointing_lab.web import write_web


def test_write_web(tmp_path: Path) -> None:
    out = tmp_path / "web"
    target = write_web(out)
    assert target.exists()
    html = target.read_text(encoding="utf-8")
    assert "http://" not in html
    assert "https://" not in html
    assert "Pointing Lab" in html


def test_web_vectors_loaded(web_vectors: dict) -> None:
    assert web_vectors["sequenceOrder_9"] == [0, 5, 1, 6, 2, 7, 3, 8, 4, 0]
    assert web_vectors["conditionOrder_0_6"] == [0, 1, 2, 3, 4, 5]
