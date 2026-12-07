"""Inline SVG chart generation for HTML reports."""

from __future__ import annotations

from typing import Any


def fitts_plot(conditions: list[dict[str, Any]]) -> str:
    """Generate an inline SVG scatter plot of MT vs nominal ID."""
    if not conditions:
        return "<p>No data.</p>"
    xs = [c["nominal_id"] for c in conditions if c["nominal_id"] is not None]
    ys = [c["mt_mean_ms"] for c in conditions if c["mt_mean_ms"] is not None]
    if not xs or not ys:
        return "<p>No data.</p>"
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    w, h = 400, 300
    pad = 40
    def sx(x: float) -> float:
        return pad + (x - x_min) / (x_max - x_min or 1) * (w - 2 * pad)
    def sy(y: float) -> float:
        return h - pad - (y - y_min) / (y_max - y_min or 1) * (h - 2 * pad)
    points = " ".join(
        f'<circle cx="{sx(c["nominal_id"]):.2f}" cy="{sy(c["mt_mean_ms"]):.2f}" r="4" />'
        for c in conditions
        if c["nominal_id"] is not None and c["mt_mean_ms"] is not None
    )
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="Fitts plot">{points}</svg>'
    )


def throughput_bars(devices: list[dict[str, Any]]) -> str:
    """Generate an inline SVG bar chart of throughput per device."""
    if not devices:
        return "<p>No data.</p>"
    max_tp = max(d["tp_mean"] or 0 for d in devices) or 1
    w, h = 400, 200
    bars = []
    for i, d in enumerate(devices):
        tp = d["tp_mean"] or 0
        bar_h = (tp / max_tp) * (h - 60)
        x = 40 + i * 80
        bars.append(
            f'<rect x="{x}" y="{h - 40 - bar_h:.2f}" width="50" '
            f'height="{bar_h:.2f}" fill="currentColor" />'
        )
        bars.append(
            f'<text x="{x + 25}" y="{h - 20}" text-anchor="middle" '
            f'font-size="12">{d["device"]}</text>'
        )
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="Throughput per device">{"".join(bars)}</svg>'
    )
