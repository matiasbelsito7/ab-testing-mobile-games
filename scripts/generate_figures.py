"""Generate final report figures."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from abtest.data import load_and_validate  # noqa: E402
from abtest.stats import (  # noqa: E402
    RANDOM_SEED,
    segment_effect,
    summarize_ab_test,
)

DATA_PATH = ROOT / "data" / "raw" / "cookie_cats.csv"
FIG_DIR = ROOT / "reports" / "figures"
CONTROL = "gate_30"
TREATMENT = "gate_40"


def save(fig: plt.Figure, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / name
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"saved {path}")


def main() -> None:
    df = load_and_validate(DATA_PATH)
    control = df[df["version"] == CONTROL]
    treatment = df[df["version"] == TREATMENT]

    # 1) Retention rates D1/D7
    metrics = ["retention_1", "retention_7"]
    rows = []
    for metric in metrics:
        rows.append({"metric": metric, "version": CONTROL, "rate": control[metric].mean()})
        rows.append({"metric": metric, "version": TREATMENT, "rate": treatment[metric].mean()})
    rates = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(metrics))
    w = 0.35
    for i, version in enumerate([CONTROL, TREATMENT]):
        vals = rates[rates["version"] == version]["rate"].to_list()
        bars = ax.bar(
            x + (i - 0.5) * w, vals, width=w, label=version, color=["#4C78A8", "#F58518"][i]
        )
        ax.bar_label(bars, fmt="%.3f", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(["D1 retention", "D7 retention (primary)"])
    ax.set_ylabel("Rate")
    ax.set_title("Retention by variant")
    ax.legend()
    ax.set_ylim(0, max(rates["rate"]) * 1.25)
    fig.tight_layout()
    save(fig, "retention_by_variant.png")

    # 2) D7 effect CI
    d7 = summarize_ab_test(df, metric="retention_7")
    fig, ax = plt.subplots(figsize=(7, 2.8))
    diff_pp = d7["diff"] * 100
    low = (d7["diff"] - d7["ci_low"]) * 100
    high = (d7["ci_high"] - d7["diff"]) * 100
    ax.errorbar(
        [diff_pp], [0], xerr=[[low], [high]], fmt="o", color="#4C78A8", capsize=6, markersize=8
    )
    ax.axvline(0, color="black", lw=1)
    ax.set_yticks([])
    ax.set_xlabel("Difference in D7 retention (gate_30 - gate_40), percentage points")
    ax.set_title("Primary metric effect (95% CI)")
    ax.text(diff_pp, 0.08, f"{diff_pp:+.2f} pp\np={d7['p_value']:.4f}", ha="center")
    fig.tight_layout()
    save(fig, "d7_effect_ci.png")

    # 3) sum_gamerounds distribution (clipped)
    fig, ax = plt.subplots(figsize=(8, 4))
    for version, color in [(CONTROL, "#4C78A8"), (TREATMENT, "#F58518")]:
        vals = df.loc[df["version"] == version, "sum_gamerounds"].clip(upper=200)
        ax.hist(vals, bins=50, alpha=0.55, label=version, color=color)
    ax.set_xlabel("sum_gamerounds (clipped at 200)")
    ax.set_ylabel("Users")
    ax.set_title("Game rounds distribution (first 14 days)")
    ax.legend()
    fig.tight_layout()
    save(fig, "gamerounds_distribution.png")

    # 4) Bayesian posterior diff
    rng = np.random.default_rng(RANDOM_SEED)
    post_a = rng.beta(
        1 + int(control["retention_7"].sum()),
        1 + len(control) - int(control["retention_7"].sum()),
        size=200_000,
    )
    post_b = rng.beta(
        1 + int(treatment["retention_7"].sum()),
        1 + len(treatment) - int(treatment["retention_7"].sum()),
        size=200_000,
    )
    diff = (post_a - post_b) * 100
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(diff, bins=80, color="#4C78A8", edgecolor="white")
    ax.axvline(0, color="black", lw=1)
    ax.axvline(np.quantile(diff, 0.025), color="#F58518", ls="--", label="95% credible interval")
    ax.axvline(np.quantile(diff, 0.975), color="#F58518", ls="--")
    ax.set_xlabel("D7 difference (gate_30 - gate_40), pp")
    ax.set_ylabel("Posterior frequency")
    ax.set_title("Bayesian posterior for D7 difference")
    ax.legend()
    fig.tight_layout()
    save(fig, "bayesian_posterior_d7.png")

    # 5) Segment effect
    seg = segment_effect(df, metric="retention_7")
    plot_seg = seg.dropna(subset=["diff"]).copy()
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(plot_seg))
    y = plot_seg["diff"] * 100
    yerr = [
        (plot_seg["diff"] - plot_seg["ci_low"]) * 100,
        (plot_seg["ci_high"] - plot_seg["diff"]) * 100,
    ]
    ax.bar(x, y, color="#4C78A8")
    ax.errorbar(x, y, yerr=yerr, fmt="none", ecolor="black", capsize=3)
    ax.axhline(0, color="black", lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels(plot_seg["segment"])
    ax.set_xlabel("sum_gamerounds segment (exploratory)")
    ax.set_ylabel("D7 diff (gate_30 - gate_40), pp")
    ax.set_title("D7 effect by engagement segment")
    fig.tight_layout()
    save(fig, "segment_effect_d7.png")

    # 6) sensitivity
    max_val = int(df["sum_gamerounds"].max())
    scenarios = {
        "All data": df,
        "Exclude max outlier": df[df["sum_gamerounds"] < max_val],
        "Exclude p99": df[df["sum_gamerounds"] <= df["sum_gamerounds"].quantile(0.99)],
    }
    sens_rows = []
    for name, g in scenarios.items():
        r = summarize_ab_test(g, metric="retention_7")
        sens_rows.append(
            {
                "scenario": name,
                "diff_pp": r["diff"] * 100,
                "ci_low_pp": r["ci_low"] * 100,
                "ci_high_pp": r["ci_high"] * 100,
                "p_value": r["p_value"],
            }
        )
    sens = pd.DataFrame(sens_rows)
    fig, ax = plt.subplots(figsize=(8, 3.2))
    y = np.arange(len(sens))
    ax.errorbar(
        sens["diff_pp"],
        y,
        xerr=[sens["diff_pp"] - sens["ci_low_pp"], sens["ci_high_pp"] - sens["diff_pp"]],
        fmt="o",
        color="#4C78A8",
        capsize=4,
    )
    ax.axvline(0, color="black", lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels(sens["scenario"])
    ax.set_xlabel("D7 diff (gate_30 - gate_40), pp")
    ax.set_title("Sensitivity analysis (D7)")
    fig.tight_layout()
    save(fig, "sensitivity_d7.png")


if __name__ == "__main__":
    main()
