"""Aggregate cell metrics into participant, device, condition, and regression tables."""

from __future__ import annotations

import math
from typing import Any

import pandas as pd

from .config import Config
from .stats import mean_ci, paired_test


def participant_table(cells: pd.DataFrame) -> pd.DataFrame:
    """Mean throughput per participant and device."""
    rows = []
    for (participant, device), group in cells.groupby(
        ["participant", "device"], sort=True
    ):
        tps = [t for t in group["tp"] if t is not None and not (isinstance(t, float) and math.isnan(t))]
        rows.append(
            {
                "participant": participant,
                "device": device,
                "tp": sum(tps) / len(tps) if tps else None,
            }
        )
    return pd.DataFrame(rows)


def device_table(
    cells: pd.DataFrame, participants: pd.DataFrame, config: Config
) -> pd.DataFrame:
    """Aggregate device-level statistics."""
    rows = []
    for device, group in cells.groupby("device", sort=True):
        ptps = participants[participants["device"] == device]["tp"]
        ptps = [t for t in ptps if t is not None and not (isinstance(t, float) and math.isnan(t))]
        n_trials = int(group["n"].sum())
        n_errors = int(group["hits"].sum())
        error_rate = (n_trials - n_errors) / n_trials if n_trials else 0.0
        mt_mean = float(group["mt_mean_ms"].mean())
        tp_mean = sum(ptps) / len(ptps) if ptps else None
        ci = mean_ci(ptps, config.confidence) if len(ptps) >= 2 else None
        rows.append(
            {
                "device": device,
                "participants": len(ptps),
                "trials": n_trials,
                "errors": n_trials - n_errors,
                "error_rate": error_rate,
                "mt_mean_ms": mt_mean,
                "tp_mean": tp_mean,
                "tp_sd": ci[1] if ci else None,
                "tp_se": ci[2] if ci else None,
                "tp_ci_low": ci[3] if ci else None,
                "tp_ci_high": ci[4] if ci else None,
            }
        )
    return pd.DataFrame(rows)


def condition_table(cells: pd.DataFrame) -> pd.DataFrame:
    """Aggregate condition-level statistics per device."""
    rows = []
    for (device, condition), group in cells.groupby(
        ["device", "condition"], sort=True
    ):
        ids = [i for i in group["nominal_id"] if not (isinstance(i, float) and math.isnan(i))]
        ides = [i for i in group["ide"] if i is not None]
        tps = [t for t in group["tp"] if t is not None]
        n_trials = int(group["n"].sum())
        n_errors = int(group["hits"].sum())
        rows.append(
            {
                "device": device,
                "condition": condition,
                "nominal_id": sum(ids) / len(ids) if ids else None,
                "amplitude": float(group["amplitude"].mean()),
                "width": float(group["width"].mean()),
                "cells": len(group),
                "trials": n_trials,
                "errors": n_trials - n_errors,
                "error_rate": (n_trials - n_errors) / n_trials if n_trials else 0.0,
                "mt_mean_ms": float(group["mt_mean_ms"].mean()),
                "ide_mean": sum(ides) / len(ides) if ides else None,
                "tp_mean": sum(tps) / len(tps) if tps else None,
            }
        )
    return pd.DataFrame(rows)


def fit_fitts(points: list[tuple[float, float]]) -> dict[str, float | None] | None:
    """Ordinary least squares fit of MT (s) on nominal ID.

    Args:
        points: List of (ID, MT_seconds) tuples.

    Returns:
        A dict with a, b, r2, ip, or None if fewer than 2 points with at
        least 2 distinct ID values.
    """
    if len(points) < 2:
        return None
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if len(set(xs)) < 2:
        return None
    n = len(points)
    xbar = sum(xs) / n
    ybar = sum(ys) / n
    sxx = sum((x - xbar) ** 2 for x in xs)
    sxy = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    if sxx == 0:
        return None
    b = sxy / sxx
    a = ybar - b * xbar
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - ybar) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot != 0 else None
    ip = 1 / b if b > 0 else None
    return {"a": a, "b": b, "r2": r2, "ip": ip}


def regression_table(conditions: pd.DataFrame) -> pd.DataFrame:
    """Per-device Fitts regression from condition means."""
    rows = []
    for device, group in conditions.groupby("device", sort=True):
        pts = [
            (r["nominal_id"], r["mt_mean_ms"] / 1000)
            for r in group.to_dict("records")
            if r["nominal_id"] is not None
        ]
        fit = fit_fitts(pts)
        rows.append(
            {
                "device": device,
                "a": fit["a"] if fit else None,
                "b": fit["b"] if fit else None,
                "r2": fit["r2"] if fit else None,
                "ip": fit["ip"] if fit else None,
                "n_conditions": len(pts),
            }
        )
    return pd.DataFrame(rows)


def comparisons_table(
    participants: pd.DataFrame, config: Config
) -> pd.DataFrame | None:
    """Paired device comparisons on participant throughput."""
    devices = sorted(participants["device"].unique())
    if config.compare:
        pair = list(config.compare)
    else:
        pair = []
        for i in range(len(devices)):
            for j in range(i + 1, len(devices)):
                pair.append([devices[i], devices[j]])
    if not pair:
        return None
    rows = []
    for a, b in pair:
        pa = participants[participants["device"] == a].set_index("participant")["tp"]
        pb = participants[participants["device"] == b].set_index("participant")["tp"]
        shared = sorted(set(pa.index) & set(pb.index))
        av = [pa[p] for p in shared if pa[p] is not None]
        bv = [pb[p] for p in shared if pb[p] is not None]
        if len(av) != len(bv) or len(av) < 2:
            rows.append(
                {
                    "a": a,
                    "b": b,
                    "n": len(shared),
                    "mean_diff": None,
                    "t": None,
                    "df": None,
                    "p": None,
                    "p_bonferroni": None,
                    "ci_low": None,
                    "ci_high": None,
                    "dz": None,
                }
            )
            continue
        res = paired_test(av, bv, config.confidence)
        rows.append(
            {
                "a": a,
                "b": b,
                "n": res["n"],
                "mean_diff": res["mean_diff"],
                "t": res["t"],
                "df": res["df"],
                "p": res["p"],
                "p_bonferroni": None,
                "ci_low": res["ci"][0] if res["ci"] else None,
                "ci_high": res["ci"][1] if res["ci"] else None,
                "dz": res["dz"],
            }
        )
    df = pd.DataFrame(rows)
    from .stats import bonferroni

    ps = df["p"].tolist()
    df["p_bonferroni"] = bonferroni(ps)
    return df


def kpis(devices: pd.DataFrame) -> dict[str, Any]:
    """Compute headline KPIs from the device table."""
    if devices.empty:
        return {}
    best = devices.loc[devices["tp_mean"].idxmax()]
    total_trials = int(devices["trials"].sum())
    total_errors = int(devices["errors"].sum())
    return {
        "best_device": best["device"],
        "best_tp": best["tp_mean"],
        "participants": int(devices["participants"].max()),
        "overall_error_rate": total_errors / total_trials if total_trials else 0.0,
    }
