"""Data loading and validation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {
    "userid": "int64",
    "version": "object",
    "sum_gamerounds": "int64",
    "retention_1": "bool",
    "retention_7": "bool",
}
VALID_VERSIONS = {"gate_30", "gate_40"}


def load_raw(path: str | Path) -> pd.DataFrame:
    """Load the raw Cookie Cats CSV."""
    return pd.read_csv(Path(path))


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

    for col in ("version", "sum_gamerounds", "retention_1", "retention_7"):
        if df[col].isna().any():
            raise ValueError(f"{col} contains nulls")

    invalid_versions = set(df["version"].dropna().unique()) - VALID_VERSIONS
    if invalid_versions:
        raise ValueError(f"Invalid version values: {sorted(invalid_versions)}")

    if (df["sum_gamerounds"] < 0).any():
        raise ValueError("sum_gamerounds contains negative values")

    for col in ("retention_1", "retention_7"):
        values = set(pd.Series(df[col].dropna().unique()).astype(bool))
        if not values.issubset({True, False}):
            raise ValueError(f"{col} must be boolean")

    return df


def load_and_validate(path: str | Path) -> pd.DataFrame:
    """Load and validate the Cookie Cats dataset."""
    df = load_raw(path)
    return validate(df)
