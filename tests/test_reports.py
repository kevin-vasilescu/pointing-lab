"""Tests for report generation."""

from pathlib import Path

from pointing_lab.analysis import analyze_paths
from pointing_lab.config import Config
from pointing_lab.report import to_html, to_markdown


def test_markdown_report(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config())
    md = to_markdown(result)
    assert "# Pointing Lab Analysis" in md
    assert "## Devices" in md
    assert "## Conditions" in md


def test_html_report(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config())
    html = to_html(result)
    assert "<html" in html
    assert "Pointing Lab Report" in html
    assert "http://" not in html
    assert "https://" not in html


def test_json_report(small_fixture: Path) -> None:
    import json

    result = analyze_paths([str(small_fixture)], Config())
    payload = json.loads(result.to_json())
    assert "cells" in payload
    assert "devices" in payload
    assert "regression" in payload
