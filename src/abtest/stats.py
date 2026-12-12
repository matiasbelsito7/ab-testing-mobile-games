"""Statistical functions for the A/B analysis."""

from __future__ import annotations

from math import ceil, sqrt
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

RANDOM_SEED = 42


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


def mde_two_proportions(
    baseline_rate: float,
    n_per_group: int,
    alpha: float = 0.05,
    power: float = 0.8,
    two_sided: bool = True,
) -> dict[str, float]:
    """Approximate minimum detectable absolute effect for two proportions.

    Uses normal approximation with unpooled variance at the alternative.
    Returns absolute MDE (delta) in proportion points (e.g. 0.007 = 0.7pp).
    """
    if not (0 < baseline_rate < 1):
        raise ValueError("baseline_rate must be between 0 and 1")
    if n_per_group <= 0:
        raise ValueError("n_per_group must be positive")
    if not (0 < alpha < 1) or not (0 < power < 1):
        raise ValueError("alpha and power must be between 0 and 1")

    z_alpha = stats.norm.ppf(1 - alpha / 2) if two_sided else stats.norm.ppf(1 - alpha)
    z_beta = stats.norm.ppf(power)

    # Iteratively solve for delta: z_alpha*se0 + z_beta*se1 = delta
    delta = 1e-4
    for _ in range(2_000_000):
        p_treatment = baseline_rate - delta
        if p_treatment <= 0:
            break
        se0 = sqrt(2 * baseline_rate * (1 - baseline_rate) / n_per_group)
        se1 = sqrt(
            baseline_rate * (1 - baseline_rate) / n_per_group
            + p_treatment * (1 - p_treatment) / n_per_group
        )
        if z_alpha * se0 + z_beta * se1 <= delta:
            return {
                "baseline_rate": float(baseline_rate),
                "n_per_group": int(n_per_group),
                "alpha": float(alpha),
                "power": float(power),
                "mde_abs": float(delta),
                "mde_rel": float(delta / baseline_rate),
            }
        delta += 1e-5

    raise RuntimeError("Could not solve MDE; check inputs")


def required_sample_size_two_proportions(
    baseline_rate: float,
    mde_abs: float,
    alpha: float = 0.05,
    power: float = 0.8,
    two_sided: bool = True,
) -> int:
    """Approximate per-group sample size needed to detect mde_abs."""
    if mde_abs <= 0 or not (0 < baseline_rate < 1):
        raise ValueError("invalid baseline_rate or mde_abs")
    p2 = baseline_rate - mde_abs
    if not (0 < p2 < 1):
        raise ValueError("mde_abs moves rate outside (0,1)")
    z_alpha = stats.norm.ppf(1 - alpha / 2) if two_sided else stats.norm.ppf(1 - alpha)
    z_beta = stats.norm.ppf(power)
    p_bar = (baseline_rate + p2) / 2
    numerator = z_alpha * sqrt(2 * p_bar * (1 - p_bar)) + z_beta * sqrt(
        baseline_rate * (1 - baseline_rate) + p2 * (1 - p2)
    )
    return int(ceil((numerator / mde_abs) ** 2))


def bootstrap_diff(
    a: np.ndarray | pd.Series,
    b: np.ndarray | pd.Series,
    *,
    stat: str = "mean",
    n_boot: int = 10_000,
    alpha: float = 0.05,
    seed: int = RANDOM_SEED,
) -> dict[str, float]:
    """Bootstrap CI for difference in location statistic (A - B).

    stat: 'mean' or 'median'.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if len(a) == 0 or len(b) == 0:
        raise ValueError("inputs must be non-empty")
    if stat not in {"mean", "median"}:
        raise ValueError("stat must be 'mean' or 'median'")

    rng = np.random.default_rng(seed)
    fn = np.mean if stat == "mean" else np.median
    obs_a = float(fn(a))
    obs_b = float(fn(b))
    obs_diff = obs_a - obs_b

    boots = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        sa = rng.choice(a, size=len(a), replace=True)
        sb = rng.choice(b, size=len(b), replace=True)
        boots[i] = fn(sa) - fn(sb)

    ci_low, ci_high = np.quantile(boots, [alpha / 2, 1 - alpha / 2])
    # two-sided p-value approximation: proportion of bootstrap diffs crossing 0
    p_low = float(np.mean(boots <= 0))
    p_high = float(np.mean(boots >= 0))
    p_value = float(min(1.0, 2 * min(p_low, p_high)))
    return {
        "stat": stat,
        "a_value": obs_a,
        "b_value": obs_b,
        "diff": obs_diff,
        "ci_low": float(ci_low),
        "ci_high": float(ci_high),
        "p_value_boot": p_value,
        "n_boot": int(n_boot),
        "alpha": float(alpha),
        "seed": int(seed),
    }


def mann_whitney_test(
    a: np.ndarray | pd.Series,
    b: np.ndarray | pd.Series,
    *,
    alpha: float = 0.05,
) -> dict[str, float]:
    """Two-sided Mann-Whitney U test (robust to skew/outliers)."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    u_stat, p_value = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {
        "u_stat": float(u_stat),
        "p_value": float(p_value),
        "alpha": float(alpha),
        "median_a": float(np.median(a)),
        "median_b": float(np.median(b)),
        "diff_median": float(np.median(a) - np.median(b)),
    }


def beta_binomial_posterior(
    successes_a: int,
    total_a: int,
    successes_b: int,
    total_b: int,
    *,
    prior_alpha: float = 1.0,
    prior_beta: float = 1.0,
    n_samples: int = 200_000,
    seed: int = RANDOM_SEED,
) -> dict[str, float]:
    """Bayesian Beta-Binomial analysis for two proportions (A - B).

    Uses conjugate Beta posterior with uniform prior by default.
    Returns posterior probability that A > B and credible interval for uplift.
    """
    rng = np.random.default_rng(seed)
    post_a = rng.beta(prior_alpha + successes_a, prior_beta + total_a - successes_a, size=n_samples)
    post_b = rng.beta(prior_alpha + successes_b, prior_beta + total_b - successes_b, size=n_samples)
    diff = post_a - post_b
    rel_lift = diff / post_b
    ci_low, ci_high = np.quantile(diff, [0.025, 0.975])
    rel_ci_low, rel_ci_high = np.quantile(rel_lift, [0.025, 0.975])
    return {
        "posterior_mean_a": float(np.mean(post_a)),
        "posterior_mean_b": float(np.mean(post_b)),
        "diff_mean": float(np.mean(diff)),
        "diff_ci_low": float(ci_low),
        "diff_ci_high": float(ci_high),
        "prob_a_gt_b": float(np.mean(post_a > post_b)),
        "prob_b_gt_a": float(np.mean(post_b > post_a)),
        "rel_lift_mean": float(np.mean(rel_lift)),
        "rel_lift_ci_low": float(rel_ci_low),
        "rel_lift_ci_high": float(rel_ci_high),
        "prior_alpha": float(prior_alpha),
        "prior_beta": float(prior_beta),
        "n_samples": int(n_samples),
        "seed": int(seed),
    }


def summarize_ab_test(
    df: pd.DataFrame,
    *,
    metric: str,
    control: str = "gate_30",
    treatment: str = "gate_40",
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Run proportion z-test for a binary retention metric."""
    c = df[df["version"] == control]
    t = df[df["version"] == treatment]
    return proportions_ztest(
        successes_a=int(c[metric].sum()),
        total_a=int(len(c)),
        successes_b=int(t[metric].sum()),
        total_b=int(len(t)),
        alpha=alpha,
    )


def segment_by_rounds(sum_gamerounds: pd.Series) -> pd.Series:
    """Predefined engagement segments (exploratory, fixed bins)."""
    bins = [-1, 0, 1, 10, 50, 100, np.inf]
    labels = ["0", "1", "2-10", "11-50", "51-100", "100+"]
    return pd.cut(sum_gamerounds, bins=bins, labels=labels)


def segment_effect(
    df: pd.DataFrame,
    *,
    metric: str = "retention_7",
    control: str = "gate_30",
    treatment: str = "gate_40",
    min_per_group: int = 200,
) -> pd.DataFrame:
    """Exploratory segment-level effect on a binary metric."""
    work = df.copy()
    work["segment"] = segment_by_rounds(work["sum_gamerounds"])
    rows: list[dict[str, Any]] = []
    for segment, g in work.groupby("segment", observed=True):
        c = g[g["version"] == control]
        t = g[g["version"] == treatment]
        row: dict[str, Any] = {
            "segment": str(segment),
            "n_control": int(len(c)),
            "n_treatment": int(len(t)),
            "rate_control": float(c[metric].mean()) if len(c) else np.nan,
            "rate_treatment": float(t[metric].mean()) if len(t) else np.nan,
        }
        if len(c) >= min_per_group and len(t) >= min_per_group:
            test = proportions_ztest(
                successes_a=int(c[metric].sum()),
                total_a=int(len(c)),
                successes_b=int(t[metric].sum()),
                total_b=int(len(t)),
            )
            row.update(
                {
                    "diff": test["diff"],
                    "ci_low": test["ci_low"],
                    "ci_high": test["ci_high"],
                    "p_value": test["p_value"],
                }
            )
        else:
            row.update({"diff": np.nan, "ci_low": np.nan, "ci_high": np.nan, "p_value": np.nan})
        rows.append(row)
    return pd.DataFrame(rows)
