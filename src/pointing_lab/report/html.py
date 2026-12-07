"""Report generation: markdown, HTML, and charts."""

from __future__ import annotations

from ..analysis import PointingResult


def to_markdown(result: PointingResult) -> str:
    """Generate a Markdown report from a PointingResult."""
    return result.to_markdown()


def to_html(result: PointingResult) -> str:
    """Generate a self-contained HTML report from a PointingResult."""
    k = result.kpis()
    rows_devices = result.devices.to_html(index=False, border=0)
    rows_conditions = result.conditions.to_html(index=False, border=0)
    rows_regression = result.regression.to_html(index=False, border=0)
    warnings = "".join(f"<li>{w}</li>" for w in result.warnings)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pointing Lab Report</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem; max-width: 900px; }}
table {{ border-collapse: collapse; margin: 1rem 0; }}
th, td {{ border: 1px solid #ccc; padding: 0.4rem 0.8rem; }}
th {{ background: #f0f0f0; }}
.kpi {{ display: inline-block; margin: 0.5rem; padding: 1rem; border: 1px solid #ccc; border-radius: 8px; }}
</style>
</head>
<body>
<h1>Pointing Lab Report</h1>
<div class="kpi">Best device: <strong>{k.get('best_device', 'n/a')}</strong></div>
<div class="kpi">Throughput: <strong>{k.get('best_tp', 0):.4f}</strong> bits/s</div>
<div class="kpi">Participants: <strong>{k.get('participants', 0)}</strong></div>
<div class="kpi">Error rate: <strong>{k.get('overall_error_rate', 0):.2%}</strong></div>
<h2>Devices</h2>
{rows_devices}
<h2>Conditions</h2>
{rows_conditions}
<h2>Regression</h2>
{rows_regression}
<h2>Warnings</h2>
<ul>{warnings}</ul>
</body>
</html>
"""
