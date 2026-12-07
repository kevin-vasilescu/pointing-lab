"""Deterministic synthetic sample-data generator."""

from __future__ import annotations

import math
import random
from pathlib import Path


def _normal(rng: random.Random) -> float:
    """Approximate a standard normal variate as the sum of 12 uniforms minus 6."""
    return sum(rng.random() for _ in range(12)) - 6


CONDITIONS = [
    (60, 20),
    (140, 20),
    (300, 20),
    (120, 40),
    (280, 40),
    (600, 40),
]


def _sequence_order(n: int) -> list[int]:
    """Selection order for an odd number of targets on a circle."""
    if n % 2 == 0 or not 3 <= n <= 15:
        raise ValueError("n must be an odd integer between 3 and 15")
    order = [0]
    i = 0
    for _ in range(n):
        i = (i + (n + 1) // 2) % n
        order.append(i)
    return order


def _target_positions(n: int, amplitude: float, cx: float, cy: float) -> list[tuple[float, float]]:
    """Target centers on a circle of diameter amplitude."""
    radius = amplitude / 2
    return [
        (
            round(cx + radius * math.cos(-math.pi / 2 + 2 * math.pi * i / n), 2),
            round(cy + radius * math.sin(-math.pi / 2 + 2 * math.pi * i / n), 2),
        )
        for i in range(n)
    ]


def generate_sample(
    n_participants: int, n_blocks: int, seed: int, out_dir: Path
) -> None:
    """Generate one CSV per participant with deterministic synthetic trials."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    skills = [0.85 + 0.30 * rng.random() for _ in range(n_participants)]
    params = {
        "mouse": (0.20, 0.20, 0.20),
        "touch": (0.30, 0.25, 0.24),
    }
    header = (
        "participant,device,block,trial,amplitude,width,start_x,start_y,"
        "target_x,target_y,hit_x,hit_y,movement_time_ms,hit,condition\n"
    )
    for p_idx in range(n_participants):
        participant = f"p{p_idx + 1:02d}"
        skill = skills[p_idx]
        rows = [header]
        trial_num = 0
        for device in ("mouse", "touch"):
            a_base, b_base, sigma = params[device]
            for block in range(1, n_blocks + 1):
                for cond_idx in range(6):
                    amplitude, width = CONDITIONS[cond_idx]
                    id_bits = int(math.log2(amplitude / width + 1))
                    positions = _target_positions(9, amplitude, 450, 450)
                    order = _sequence_order(9)
                    prev = positions[order[0]]
                    for step in range(1, 10):
                        trial_num += 1
                        target = positions[order[step]]
                        z1 = _normal(rng)
                        z2 = _normal(rng)
                        z3 = _normal(rng)
                        event = rng.random()
                        mt_ms = max(
                            150,
                            round(
                                1000
                                * (a_base + b_base * id_bits)
                                * skill
                                * (1 + 0.12 * z3)
                            ),
                        )
                        if event < 0.01:
                            mt_ms += 12000
                        ax = (target[0] - prev[0])
                        ay = (target[1] - prev[1])
                        length = math.hypot(ax, ay)
                        if length < 1e-12:
                            ux, uy = 1.0, 0.0
                        else:
                            ux, uy = ax / length, ay / length
                        offset_axis = z1 * sigma * width
                        offset_perp = z2 * sigma * width
                        if event < 0.005:
                            offset_axis += 3 * width
                        hit_x = round(target[0] + ux * offset_axis - uy * offset_perp, 2)
                        hit_y = round(target[1] + uy * offset_axis + ux * offset_perp, 2)
                        dist = math.hypot(hit_x - target[0], hit_y - target[1])
                        hit = 1 if dist <= width / 2 else 0
                        rows.append(
                            f"{participant},{device},{block},{trial_num},{amplitude},{width},"
                            f"{prev[0]},{prev[1]},{target[0]},{target[1]},{hit_x},{hit_y},"
                            f"{mt_ms:.1f},{hit},A{amplitude}W{width}\n"
                        )
                        prev = (hit_x, hit_y)
        (out_dir / f"{participant}.csv").write_text("".join(rows), encoding="utf-8")
