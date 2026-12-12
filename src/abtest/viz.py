"""Plotting helpers."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd


def plot_retention_by_variant(df: pd.DataFrame, metric: str = "retention_7") -> plt.Figure:
    """Bar plot of retention rate by variant."""
    summary = df.groupby("version", as_index=False)[metric].mean().rename(columns={metric: "rate"})
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(summary["version"], summary["rate"], color=["#4C78A8", "#F58518"][: len(summary)])
    ax.set_title(f"{metric} by variant")
    ax.set_ylabel("Rate")
    ax.set_xlabel("Version")
    upper = float(summary["rate"].max() * 1.3) if not summary.empty else 1.0
    ax.set_ylim(0, upper)
    ax.bar_label(bars, fmt="%.3f")
    fig.tight_layout()
    return fig
