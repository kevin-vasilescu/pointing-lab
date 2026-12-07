"""Benchmark: generate 1,000,000 trial rows and time analyze()."""

from __future__ import annotations

import time

import numpy as np
import pandas as pd

from pointing_lab.analysis import analyze
from pointing_lab.config import Config


def bench() -> float:
    """Generate 1M synthetic trials and time the analyze pipeline."""
    rng = np.random.default_rng(42)
    n = 1_000_000
    df = pd.DataFrame(
        {
            "participant": [f"p{i // 100000:02d}" for i in range(n)],
            "device": ["mouse" if i % 2 == 0 else "touch" for i in range(n)],
            "amplitude": rng.uniform(50, 600, n),
            "width": rng.uniform(10, 60, n),
            "block": rng.integers(1, 4, n),
            "trial": rng.integers(1, 100, n),
            "start_x": np.zeros(n),
            "start_y": np.zeros(n),
            "target_x": rng.uniform(0, 600, n),
            "target_y": np.zeros(n),
            "hit_x": rng.uniform(0, 600, n),
            "hit_y": np.zeros(n),
            "movement_time_ms": rng.uniform(200, 2000, n),
            "hit": rng.integers(0, 2, n),
            "condition": "bench",
        }
    )
    start = time.perf_counter()
    analyze(df, Config())
    return time.perf_counter() - start


if __name__ == "__main__":
    elapsed = bench()
    print(f"analyze() on 1,000,000 trials: {elapsed:.3f} s")
