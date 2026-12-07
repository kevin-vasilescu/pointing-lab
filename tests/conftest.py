"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def small_fixture() -> Path:
    """Path to the Example 9 small fixture."""
    return Path(__file__).parent / "fixtures" / "small" / "trials.csv"


@pytest.fixture
def web_vectors() -> dict:
    """Load the shared web vectors fixture."""
    import json

    path = Path(__file__).parent / "fixtures" / "web_vectors.json"
    return json.loads(path.read_text(encoding="utf-8"))
