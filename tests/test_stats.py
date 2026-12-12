import pandas as pd

from abtest.data import validate
from abtest.stats import check_srm, proportions_ztest, retention_rate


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


def test_validate_rejects_duplicate_userid() -> None:
    df = _sample_df()
    df.loc[1, "userid"] = 1
    try:
        validate(df)
    except ValueError as exc:
        assert "duplicated" in str(exc)
    else:
        raise AssertionError("Expected ValueError for duplicate userid")


def test_check_srm_balanced() -> None:
    result = check_srm(4500, 4500)
    assert result["passes"] is True
    assert result["p_value"] == 1.0
    assert result["expected_control"] == 4500
    assert result["expected_treatment"] == 4500
    assert result["chi2"] == 0.0


def test_check_srm_detects_mismatch() -> None:
    result = check_srm(6000, 3000)
    assert result["passes"] is False
    assert result["p_value"] < 0.01
    assert result["n_control"] == 6000
    assert result["n_treatment"] == 3000


def test_retention_rate() -> None:
    assert retention_rate(25, 100) == 0.25


def test_proportions_ztest_returns_keys() -> None:
    result = proportions_ztest(200, 1000, 180, 1000)
    expected = {
        "rate_a",
        "rate_b",
        "diff",
        "rel_lift",
        "z_stat",
        "p_value",
        "ci_low",
        "ci_high",
        "alpha",
    }
    assert expected.issubset(result.keys())
    assert result["diff"] > 0
