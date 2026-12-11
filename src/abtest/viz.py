"""Plotting helpers."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def plot_retention_by_variant(df: pd.DataFrame, metric: str = "retention_7") -> plt.Figure:
    """Bar plot of retention rate by variant."""
    summary = df.groupby("version", as_index=False)[metric].mean().rename(columns={metric: "rate"})
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(data=summary, x="version", y="rate", ax=ax)
    ax.set_title(f"{metric} by variant")
    ax.set_ylabel("Rate")
    ax.set_xlabel("Version")
    ax.set_ylim(0, summary["rate"].max() * 1.3 if not summary.empty else 1)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.3f")
    fig.tight_layout()
    return fig
