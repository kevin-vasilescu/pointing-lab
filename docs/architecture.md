# Architecture

## Data flow

CSV files are loaded and validated, then cleaned (duplicates, zero-length, timeouts, outliers), grouped into cells (participant, device, condition), and aggregated into participant, device, condition, and regression tables. Comparisons are computed on participant throughput. Reports are rendered from these tables.

## Methodological conventions

- Sample SD with ddof=1.
- All trials (including errors) are included in the effective-width calculation.
- Mean-of-cell-means aggregation for participant and device throughput.
- Regression on condition means.
- One task axis only; the perpendicular error component is ignored except for the miss distance.

These are choices, not truths; they follow the ISO 9241-9 / MacKenzie recommendations as interpreted in this spec.
