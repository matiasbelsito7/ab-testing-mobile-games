"""Statistical functions for the A/B analysis."""

from __future__ import annotations

import numpy as np
from scipy import stats


def check_srm(
    n_control: int,
    n_treatment: int,
    expected_ratio: float = 0.5,
    alpha: float = 0.01,
) -> dict[str, float | bool]:
    """Check sample ratio mismatch using a chi-square goodness-of-fit test."""
    total = n_control + n_treatment
    expected_control = total * expected_ratio
    expected_treatment = total * (1 - expected_ratio)
    chi2, p_value = stats.chisquare(
        [n_control, n_treatment],
        f_exp=[expected_control, expected_treatment],
    )
    return {
        "n_control": n_control,
        "n_treatment": n_treatment,
        "expected_control": expected_control,
        "expected_treatment": expected_treatment,
        "chi2": float(chi2),
        "p_value": float(p_value),
        "passes": bool(p_value >= alpha),
        "alpha": alpha,
    }


def retention_rate(successes: int, total: int) -> float:
    """Compute a retention/conversion rate."""
    if total <= 0:
        raise ValueError("total must be positive")
    return successes / total


def proportions_ztest(
    successes_a: int,
    total_a: int,
    successes_b: int,
    total_b: int,
    alpha: float = 0.05,
) -> dict[str, float]:
    """Two-sided z-test for difference in proportions (A - B)."""
    p_a = retention_rate(successes_a, total_a)
    p_b = retention_rate(successes_b, total_b)
    diff = p_a - p_b
    pooled = (successes_a + successes_b) / (total_a + total_b)
    se = np.sqrt(pooled * (1 - pooled) * (1 / total_a + 1 / total_b))
    if se == 0:
        z_stat = 0.0
        p_value = 1.0
    else:
        z_stat = diff / se
        p_value = float(2 * stats.norm.sf(abs(z_stat)))

    se_unpooled = np.sqrt((p_a * (1 - p_a) / total_a) + (p_b * (1 - p_b) / total_b))
    z_crit = stats.norm.ppf(1 - alpha / 2)
    ci_low = diff - z_crit * se_unpooled
    ci_high = diff + z_crit * se_unpooled
    rel_lift = (diff / p_b) if p_b != 0 else float("nan")

    return {
        "rate_a": float(p_a),
        "rate_b": float(p_b),
        "diff": float(diff),
        "rel_lift": float(rel_lift),
        "z_stat": float(z_stat),
        "p_value": p_value,
        "ci_low": float(ci_low),
        "ci_high": float(ci_high),
        "alpha": alpha,
    }
