"""Statistics: Student t distribution, confidence intervals, paired tests."""

from __future__ import annotations

import math
from typing import Sequence


def student_t_cdf(t: float, df: int) -> float:
    """CDF of the Student t distribution with df degrees of freedom.

    Uses the exact finite series from Abramowitz and Stegun 26.7.3 and 26.7.4.

    Args:
        t: The t statistic.
        df: Degrees of freedom; must be an integer >= 1.

    Returns:
        The cumulative probability P(T <= t).

    Raises:
        ValueError: If df < 1.
    """
    if df < 1:
        raise ValueError("df must be >= 1")
    if t == 0:
        return 0.5
    theta = math.atan(t / math.sqrt(df))
    sign = 1.0 if t > 0 else -1.0
    if df % 2 == 1:
        if df == 1:
            a = 2 * theta / math.pi
        else:
            s = 0.0
            cos_t = math.cos(theta)
            num = 1.0
            den = 1.0
            power = cos_t
            for j in range(1, (df - 1) // 2 + 1):
                if j > 1:
                    num *= 2 * (j - 1)
                    den *= 2 * j - 1
                s += (num / den) * power
                power *= cos_t * cos_t
            a = (2 / math.pi) * (theta + math.sin(theta) * s)
    else:
        if df == 2:
            a = math.sin(theta)
        else:
            s = 1.0
            cos_t = math.cos(theta)
            num = 1.0
            den = 2.0
            power = cos_t * cos_t
            for j in range(1, df // 2):
                s += (num / den) * power
                num *= 2 * j + 1
                den *= 2 * (j + 1)
                power *= cos_t * cos_t
            a = math.sin(theta) * s
    return 0.5 + sign * a / 2


def student_t_ppf(p: float, df: int) -> float:
    """Inverse CDF (quantile function) of the Student t distribution.

    Uses bisection on the CDF with an expanding bracket.

    Args:
        p: Probability in (0, 1).
        df: Degrees of freedom; must be an integer >= 1.

    Returns:
        The t value whose CDF equals p.

    Raises:
        ValueError: If p is not in (0, 1) or df < 1.
    """
    if not 0 < p < 1:
        raise ValueError("p must be in (0, 1)")
    if df < 1:
        raise ValueError("df must be >= 1")
    lo, hi = -1.0, 1.0
    while student_t_cdf(lo, df) > p:
        lo *= 2
    while student_t_cdf(hi, df) < p:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if student_t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-12:
            break
    return (lo + hi) / 2


def mean_ci(
    values: Sequence[float], confidence: float = 0.95
) -> tuple[float, float, float, float, float] | None:
    """Compute a mean confidence interval using the Student t distribution.

    Args:
        values: The sample values.
        confidence: Confidence level in (0, 1).

    Returns:
        A tuple of (mean, sd, se, lower, upper), or None if fewer than 2 values.
    """
    n = len(values)
    if n < 2:
        return None
    mean = sum(values) / n
    variance = sum((x - mean) ** 2 for x in values) / (n - 1)
    sd = math.sqrt(variance)
    se = sd / math.sqrt(n)
    t_crit = student_t_ppf(1 - (1 - confidence) / 2, n - 1)
    half = t_crit * se
    return (mean, sd, se, mean - half, mean + half)


def paired_test(
    a_values: Sequence[float],
    b_values: Sequence[float],
    confidence: float = 0.95,
) -> dict[str, float | int | tuple[float, float] | None]:
    """Paired t test comparing two matched samples.

    Args:
        a_values: First sample.
        b_values: Second sample, paired with a_values.
        confidence: Confidence level for the interval.

    Returns:
        A dict with n, mean_diff, t, df, p, ci, and dz. Statistics are None
        when there are fewer than 2 pairs or the difference SD is zero.
    """
    if len(a_values) != len(b_values) or len(a_values) < 2:
        return {
            "n": len(a_values),
            "mean_diff": None,
            "t": None,
            "df": None,
            "p": None,
            "ci": None,
            "dz": None,
        }
    d = [b - a for a, b in zip(a_values, b_values)]
    n = len(d)
    mean_d = sum(d) / n
    var_d = sum((x - mean_d) ** 2 for x in d) / (n - 1)
    sd_d = math.sqrt(var_d)
    df = n - 1
    if sd_d == 0:
        return {
            "n": n,
            "mean_diff": mean_d,
            "t": None,
            "df": df,
            "p": None,
            "ci": None,
            "dz": None,
        }
    se = sd_d / math.sqrt(n)
    t = mean_d / se
    p = 2 * (1 - student_t_cdf(abs(t), df))
    t_crit = student_t_ppf(1 - (1 - confidence) / 2, df)
    ci = (mean_d - t_crit * se, mean_d + t_crit * se)
    dz = mean_d / sd_d
    return {
        "n": n,
        "mean_diff": mean_d,
        "t": t,
        "df": df,
        "p": p,
        "ci": ci,
        "dz": dz,
    }


def bonferroni(ps: Sequence[float | None]) -> list[float | None]:
    """Apply a Bonferroni correction to a sequence of p-values.

    Args:
        ps: Sequence of p-values or None.

    Returns:
        A list of adjusted p-values; None stays None and is excluded from m.
    """
    valid = [p for p in ps if p is not None]
    m = len(valid)
    return [None if p is None else min(1.0, m * p) for p in ps]
