"""Frozen analysis configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    """Analysis configuration for the pointing-lab pipeline.

    Attributes:
        formulation: Nominal index-of-difficulty formulation.
        ew_coefficient: Multiplier for the effective width.
        confidence: Confidence level for intervals.
        outlier_factor: Miss-distance outlier threshold, or None to disable.
        max_mt_ms: Maximum allowed movement time in milliseconds.
        min_trials: Minimum valid trials per cell.
        compare: Optional pair of device labels to compare.
    """

    formulation: str = "shannon"
    ew_coefficient: float = 4.133
    confidence: float = 0.95
    outlier_factor: float | None = 2.0
    max_mt_ms: float = 10000.0
    min_trials: int = 3
    compare: tuple[str, str] | None = None

    def __post_init__(self) -> None:
        """Validate configuration values with friendly error messages."""
        if self.formulation not in ("shannon", "welford", "fitts"):
            raise ValueError(
                f"formulation must be one of shannon, welford, fitts; got {self.formulation!r}"
            )
        if self.ew_coefficient <= 0:
            raise ValueError("ew_coefficient must be > 0")
        if not 0 < self.confidence < 1:
            raise ValueError("confidence must be in (0, 1)")
        if self.outlier_factor is not None and self.outlier_factor < 1:
            raise ValueError("outlier_factor must be >= 1 or None")
        if self.max_mt_ms <= 0:
            raise ValueError("max_mt_ms must be > 0")
        if self.min_trials < 2:
            raise ValueError("min_trials must be >= 2")
