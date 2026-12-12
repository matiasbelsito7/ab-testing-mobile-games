from __future__ import annotations

import pandas as pd
import pytest

from abtest.data import load_and_validate, quality_summary, validate


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "userid": [1, 2, 3, 4],
            "version": ["gate_30", "gate_40", "gate_30", "gate_40"],
            "sum_gamerounds": [10, 20, 0, 5],
            "retention_1": [True, False, False, True],
            "retention_7": [False, False, True, False],
        }
    )


def test_validate_accepts_valid_df() -> None:
    df = validate(_sample_df())
    assert len(df) == 4
    assert set(df["version"].unique()) == {"gate_30", "gate_40"}


def test_validate_rejects_duplicate_userid() -> None:
    df = _sample_df()
    df.loc[1, "userid"] = 1
    with pytest.raises(ValueError, match="duplicated"):
        validate(df)


def test_validate_rejects_invalid_version() -> None:
    df = _sample_df()
    df.loc[0, "version"] = "gate_50"
    with pytest.raises(ValueError, match="Invalid version values"):
        validate(df)


def test_validate_rejects_null() -> None:
    df = _sample_df().astype({"retention_1": "object"})
    df.loc[0, "retention_1"] = None
    with pytest.raises(ValueError, match="retention_1 contains nulls"):
        validate(df)


def test_validate_rejects_negative_gamerounds() -> None:
    df = _sample_df()
    df.loc[2, "sum_gamerounds"] = -1
    with pytest.raises(ValueError, match="negative"):
        validate(df)


def test_validate_rejects_missing_column() -> None:
    df = _sample_df().drop(columns=["retention_7"])
    with pytest.raises(ValueError, match="Missing required columns"):
        validate(df)


def test_load_and_validate_reads_csv(tmp_path) -> None:
    df = _sample_df()
    path = tmp_path / "cookie_cats.csv"
    df.to_csv(path, index=False)

    loaded = load_and_validate(path)

    assert len(loaded) == 4
    assert loaded["userid"].dtype.name == "int64"
    assert loaded["sum_gamerounds"].dtype.name == "int64"
    assert loaded["retention_1"].dtype.name == "bool"


def test_quality_summary_counts() -> None:
    summary = quality_summary(_sample_df())
    assert summary["rows"] == 4
    assert summary["duplicates_userid"] == 0
    assert summary["counts_by_version"] == {"gate_30": 2, "gate_40": 2}
    assert summary["sum_gamerounds_min"] == 0
    assert summary["sum_gamerounds_max"] == 20
    assert summary["retention_1_rate"] == 0.5
    assert summary["retention_7_rate"] == 0.25
