"""End-to-end analysis pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from .aggregate import (
    comparisons_table,
    condition_table,
    device_table,
    kpis,
    participant_table,
    regression_table,
)
from .config import Config
from .io import load_trials
from .trials import clean_trials, make_cells


@dataclass
class PointingResult:
    """Container for the full analysis result."""

    cells: pd.DataFrame
    participants: pd.DataFrame
    devices: pd.DataFrame
    conditions: pd.DataFrame
    regression: pd.DataFrame
    comparisons: pd.DataFrame | None
    warnings: list[str] = field(default_factory=list)
    drop_counters: dict[str, int] = field(default_factory=dict)
    config: Config = field(default_factory=Config)

    def participants_df(self) -> pd.DataFrame:
        """Return the participant-level table."""
        return self.participants

    def devices_df(self) -> pd.DataFrame:
        """Return the device-level table."""
        return self.devices

    def conditions_df(self) -> pd.DataFrame:
        """Return the condition-level table."""
        return self.conditions

    def regression_df(self) -> pd.DataFrame:
        """Return the regression table."""
        return self.regression

    def comparisons_df(self) -> pd.DataFrame | None:
        """Return the comparisons table, or None if no comparison was run."""
        return self.comparisons

    def kpis(self) -> dict[str, Any]:
        """Return headline KPIs."""
        return kpis(self.devices)

    def to_json(self) -> str:
        """Serialize the result to a JSON string with sorted keys."""
        import json

        payload = {
            "cells": self.cells.to_dict("records"),
            "participants": self.participants.to_dict("records"),
            "devices": self.devices.to_dict("records"),
            "conditions": self.conditions.to_dict("records"),
            "regression": self.regression.to_dict("records"),
            "comparisons": (
                self.comparisons.to_dict("records") if self.comparisons is not None else None
            ),
            "warnings": self.warnings,
            "drop_counters": self.drop_counters,
            "config": {
                "formulation": self.config.formulation,
                "ew_coefficient": self.config.ew_coefficient,
                "confidence": self.config.confidence,
                "outlier_factor": self.config.outlier_factor,
                "max_mt_ms": self.config.max_mt_ms,
                "min_trials": self.config.min_trials,
                "compare": list(self.config.compare) if self.config.compare else None,
            },
        }
        return json.dumps(payload, sort_keys=True, indent=2, default=str)

    def to_markdown(self) -> str:
        """Serialize the result to a Markdown report."""
        lines = ["# Pointing Lab Analysis", ""]
        k = self.kpis()
        if k:
            lines.append(
                f"Best device by throughput: **{k['best_device']}** "
                f"({k['best_tp']:.4f} bits/s)."
            )
            lines.append("")
        lines.append("## Devices")
        lines.append("")
        lines.append(self.devices.to_markdown(index=False))
        lines.append("")
        lines.append("## Conditions")
        lines.append("")
        lines.append(self.conditions.to_markdown(index=False))
        lines.append("")
        lines.append("## Regression")
        lines.append("")
        lines.append(self.regression.to_markdown(index=False))
        if self.comparisons is not None:
            lines.append("")
            lines.append("## Comparisons")
            lines.append("")
            lines.append(self.comparisons.to_markdown(index=False))
        if self.warnings:
            lines.append("")
            lines.append("## Warnings")
            lines.append("")
            for w in self.warnings:
                lines.append(f"- {w}")
        return "\n".join(lines)


def analyze(trials: pd.DataFrame, config: Config | None = None) -> PointingResult:
    """Run the full analysis pipeline on a trial DataFrame.

    Args:
        trials: Raw trial DataFrame (as loaded by load_trials).
        config: Analysis configuration; defaults to Config().

    Returns:
        A PointingResult with all tables and warnings.

    Raises:
        ValueError: If no cells remain after filtering.
    """
    cfg = config or Config()
    cleaned, counters = clean_trials(trials, cfg)
    cells = make_cells(cleaned, cfg)
    if cells.empty:
        raise ValueError("no cells left after filtering")
    participants = participant_table(cells)
    devices = device_table(cells, participants, cfg)
    conditions = condition_table(cells)
    regression = regression_table(conditions)
    comparisons = comparisons_table(participants, cfg)
    warnings: list[str] = []
    if counters["duplicates"]:
        warnings.append(f"{counters['duplicates']} duplicate trial keys dropped")
    if counters["zero_length"]:
        warnings.append(f"{counters['zero_length']} zero-length trials dropped")
    if counters["timeouts"]:
        warnings.append(f"{counters['timeouts']} timeout trials dropped")
    if counters["outliers"]:
        warnings.append(f"{counters['outliers']} outlier trials dropped")
    if len(cells) < 10:
        warnings.append("cells have fewer than 10 trials; effective width is unreliable")
    if devices["participants"].max() < 8:
        warnings.append("fewer than 8 participants; intervals are wide")
    for _, row in regression.iterrows():
        if row["n_conditions"] < 3:
            warnings.append(
                f"regression for {row['device']} uses {row['n_conditions']} conditions; "
                "R2 is uninformative"
            )
    return PointingResult(
        cells=cells,
        participants=participants,
        devices=devices,
        conditions=conditions,
        regression=regression,
        comparisons=comparisons,
        warnings=warnings,
        drop_counters=counters,
        config=cfg,
    )


def analyze_paths(paths: list[str], config: Config | None = None) -> PointingResult:
    """Load trials from paths and run the full analysis pipeline."""
    df = load_trials(paths)
    return analyze(df, config)
