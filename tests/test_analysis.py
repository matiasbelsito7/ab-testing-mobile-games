from __future__ import annotations

import numpy as np
import pandas as pd

from abtest.stats import (
    beta_binomial_posterior,
    bootstrap_diff,
    mann_whitney_test,
    segment_by_rounds,
    segment_effect,
    summarize_ab_test,
)


def _ab_df() -> pd.DataFrame:
    # deterministic small dataset: control slightly better retention
    rows = []
    for i in range(500):
        rows.append(
            {
                "userid": i,
                "version": "gate_30",
                "sum_gamerounds": i % 120,
                "retention_1": i % 2 == 0,
                "retention_7": i % 5 != 0,  # 0.8
            }
        )
    for i in range(500, 1000):
        rows.append(
            {
                "userid": i,
                "version": "gate_40",
                "sum_gamerounds": i % 120,
                "retention_1": i % 2 == 0,
                "retention_7": i % 4 != 0,  # 0.75
            }
        )
    return pd.DataFrame(rows)


def test_bootstrap_diff_mean_deterministic() -> None:
    a = np.array([1, 2, 3, 4, 5, 6, 7, 8])
    b = np.array([1, 1, 2, 2, 3, 3, 4, 4])
    r1 = bootstrap_diff(a, b, stat="mean", n_boot=2000, seed=123)
    r2 = bootstrap_diff(a, b, stat="mean", n_boot=2000, seed=123)
    assert r1 == r2
    assert r1["diff"] > 0
    assert r1["ci_low"] < r1["ci_high"]


def test_bootstrap_diff_median() -> None:
    a = np.array([0, 0, 0, 100, 100])
    b = np.array([0, 0, 0, 0, 1])
    r = bootstrap_diff(a, b, stat="median", n_boot=1000, seed=7)
    assert r["stat"] == "median"
    assert r["a_value"] == 0.0
    assert r["b_value"] == 0.0


def test_mann_whitney_detects_shift() -> None:
    rng = np.random.default_rng(1)
    a = rng.normal(0, 1, 500)
    b = rng.normal(1, 1, 500)
    r = mann_whitney_test(a, b)
    assert r["p_value"] < 0.001
    assert r["diff_median"] < 0


def test_beta_binomial_posterior_direction() -> None:
    r = beta_binomial_posterior(2000, 10000, 1800, 10000, n_samples=50000, seed=42)
    assert 0.0 <= r["prob_a_gt_b"] <= 1.0
    assert r["prob_a_gt_b"] > 0.99
    assert r["diff_mean"] > 0
    assert r["diff_ci_low"] < r["diff_ci_high"]


def test_beta_binomial_posterior_deterministic() -> None:
    a = beta_binomial_posterior(200, 1000, 180, 1000, n_samples=10000, seed=99)
    b = beta_binomial_posterior(200, 1000, 180, 1000, n_samples=10000, seed=99)
    assert a == b


def test_summarize_ab_test_matches_proportions() -> None:
    df = _ab_df()
    r = summarize_ab_test(df, metric="retention_7")
    assert r["rate_a"] == 0.8
    assert r["rate_b"] == 0.75
    assert round(r["diff"], 6) == 0.05


def test_segment_by_rounds_bins() -> None:
    s = pd.Series([0, 1, 2, 10, 11, 50, 51, 100, 101, 500])
    labels = segment_by_rounds(s).astype(str).tolist()
    assert labels == [
        "0",
        "1",
        "2-10",
        "2-10",
        "11-50",
        "11-50",
        "51-100",
        "51-100",
        "100+",
        "100+",
    ]


def test_segment_effect_returns_rows() -> None:
    df = _ab_df()
    out = segment_effect(df, metric="retention_7", min_per_group=10)
    assert not out.empty
    assert {"segment", "n_control", "n_treatment", "diff", "p_value"}.issubset(out.columns)
    # bins are fixed; this fixture spans all ranges
    assert len(out) == 6
