"""Data loading and validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = ("userid", "version", "sum_gamerounds", "retention_1", "retention_7")
VALID_VERSIONS = {"gate_30", "gate_40"}
BOOL_COLUMNS = ("retention_1", "retention_7")


def load_raw(path: str | Path) -> pd.DataFrame:
    """Load the raw Cookie Cats CSV."""
    df = pd.read_csv(Path(path))
    return _coerce_types(df)


def _coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "userid" in out.columns:
        out["userid"] = pd.to_numeric(out["userid"], errors="raise").astype("int64")
    if "sum_gamerounds" in out.columns:
        out["sum_gamerounds"] = pd.to_numeric(out["sum_gamerounds"], errors="raise").astype("int64")
    for col in BOOL_COLUMNS:
        if col in out.columns and out[col].dtype == object:
            lowered = out[col].astype(str).str.strip().str.lower()
            mapping = {"true": True, "false": False, "1": True, "0": False}
            if not set(lowered.unique()).issubset(mapping.keys()):
                bad = sorted(set(lowered.unique()) - set(mapping.keys()))
                raise ValueError(f"{col} contains non-boolean values: {bad}")
            out[col] = lowered.map(mapping)
    for col in BOOL_COLUMNS:
        if col in out.columns:
            out[col] = out[col].astype("bool")
    if "version" in out.columns:
        out["version"] = out["version"].astype(str).str.strip()
    return out


def validate(df: pd.DataFrame) -> pd.DataFrame:
    """Validate schema and basic data-quality rules. Returns the dataframe if valid."""
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    if df["userid"].isna().any():
        raise ValueError("userid contains nulls")
    if df["userid"].duplicated().any():
        dupes = int(df["userid"].duplicated().sum())
        raise ValueError(f"userid contains {dupes} duplicated rows")

    for col in REQUIRED_COLUMNS:
        if df[col].isna().any():
            raise ValueError(f"{col} contains nulls")

    invalid_versions = set(df["version"].dropna().unique()) - VALID_VERSIONS
    if invalid_versions:
        raise ValueError(f"Invalid version values: {sorted(invalid_versions)}")

    if (df["sum_gamerounds"] < 0).any():
        raise ValueError("sum_gamerounds contains negative values")

    for col in BOOL_COLUMNS:
        values = set(pd.Series(df[col].astype(bool)).unique())
        if not values.issubset({True, False}):
            raise ValueError(f"{col} must be boolean")

    return df


def load_and_validate(path: str | Path) -> pd.DataFrame:
    """Load and validate the Cookie Cats dataset."""
    df = load_raw(path)
    return validate(df)


def quality_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Return a reproducible data-quality summary."""
    summary: dict[str, Any] = {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "duplicates_userid": int(df["userid"].duplicated().sum()) if "userid" in df else None,
        "null_counts": {col: int(df[col].isna().sum()) for col in df.columns},
    }
    if "version" in df.columns:
        summary["counts_by_version"] = {k: int(v) for k, v in df["version"].value_counts().items()}
    if "sum_gamerounds" in df.columns:
        summary["sum_gamerounds_min"] = int(df["sum_gamerounds"].min())
        summary["sum_gamerounds_max"] = int(df["sum_gamerounds"].max())
        summary["sum_gamerounds_mean"] = float(df["sum_gamerounds"].mean())
    for col in BOOL_COLUMNS:
        if col in df.columns:
            summary[f"{col}_rate"] = float(df[col].astype(bool).mean())
    return summary
