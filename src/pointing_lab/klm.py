"""Keystroke-Level Model (KLM) parser and estimator."""

from __future__ import annotations

import re
from typing import Any

DEFAULT_TIMES: dict[str, float] = {
    "K": 0.28,
    "P": 1.10,
    "H": 0.40,
    "M": 1.35,
    "B": 0.10,
}

_TOKEN_RE = re.compile(r"^(\d*)([KPHMB]|R:(\d*\.?\d+))$", re.IGNORECASE)


def parse_klm(sequence: str) -> list[tuple[str, int | float]]:
    """Parse a KLM sequence into a list of (operator, count_or_seconds) tuples.

    Args:
        sequence: Whitespace-separated KLM tokens.

    Returns:
        A list of (operator, count) for K/P/H/M/B and ("R", seconds) for R.

    Raises:
        ValueError: On empty, unknown, or malformed tokens.
    """
    tokens = sequence.split()
    if not tokens:
        raise ValueError("empty KLM sequence")
    result: list[tuple[str, int | float]] = []
    for token in tokens:
        m = _TOKEN_RE.match(token)
        if not m:
            if token.upper() == "BB":
                raise ValueError(f"unknown operator in {token!r}; use 2B for two clicks")
            raise ValueError(f"unknown or malformed KLM token: {token!r}")
        count_str, op, r_val = m.groups()
        op = op.upper()
        if op == "R":
            if r_val is None or r_val == "":
                raise ValueError(f"R requires a value: {token!r}")
            seconds = float(r_val)
            if seconds < 0:
                raise ValueError(f"R value must be >= 0: {token!r}")
            result.append(("R", seconds))
        else:
            count = int(count_str) if count_str else 1
            if count == 0:
                raise ValueError(f"count must be >= 1: {token!r}")
            result.append((op, count))
    return result


def klm_time(
    sequence: str,
    overrides: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Compute KLM total time and per-operator breakdown.

    Args:
        sequence: Whitespace-separated KLM tokens.
        overrides: Optional dict mapping operator letters to times in seconds.

    Returns:
        A dict with total (seconds), operators (per-op count/time/share),
        and categories (mental, physical, system).
    """
    times = dict(DEFAULT_TIMES)
    if overrides:
        for op, val in overrides.items():
            op = op.upper()
            if op not in times:
                raise ValueError(f"unknown operator for override: {op!r}")
            if val < 0:
                raise ValueError(f"override time must be >= 0 for {op!r}")
            times[op] = val
    parsed = parse_klm(sequence)
    total = 0.0
    op_counts: dict[str, int] = {}
    op_times: dict[str, float] = {}
    for op, count in parsed:
        if op == "R":
            t = count
        else:
            t = times[op] * count
        total += t
        op_counts[op] = op_counts.get(op, 0) + (count if isinstance(count, int) else 1)
        op_times[op] = op_times.get(op, 0.0) + t
    categories = {
        "mental": op_times.get("M", 0.0),
        "physical": sum(op_times.get(k, 0.0) for k in ("K", "P", "H", "B")),
        "system": op_times.get("R", 0.0),
    }
    operators = {}
    for op in sorted(set(list(op_counts) + list(op_times))):
        c = op_counts.get(op, 0)
        t = op_times.get(op, 0.0)
        operators[op] = {
            "count": c,
            "time": round(t, 6),
            "share": round(t / total, 6) if total > 0 else 0.0,
        }
    return {
        "total": round(total, 6),
        "operators": operators,
        "categories": {k: round(v, 6) for k, v in categories.items()},
    }


def klm_compare(
    seq_a: str, seq_b: str, overrides: dict[str, float] | None = None
) -> dict[str, Any]:
    """Compare two KLM sequences: B total minus A total and percent change."""
    ra = klm_time(seq_a, overrides)
    rb = klm_time(seq_b, overrides)
    delta = round(rb["total"] - ra["total"], 6)
    pct = round(delta / ra["total"] * 100, 6) if ra["total"] != 0 else None
    return {"a": ra, "b": rb, "delta": delta, "percent_change": pct}
