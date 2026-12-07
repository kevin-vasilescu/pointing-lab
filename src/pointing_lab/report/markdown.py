"""Markdown report generation."""

from __future__ import annotations

from ..analysis import PointingResult


def to_markdown(result: PointingResult) -> str:
    """Generate a Markdown report from a PointingResult."""
    return result.to_markdown()
