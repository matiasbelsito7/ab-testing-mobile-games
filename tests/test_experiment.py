import pytest

from abtest.stats import mde_two_proportions, required_sample_size_two_proportions


def test_mde_reasonable_for_cookie_cats_scale() -> None:
    result = mde_two_proportions(baseline_rate=0.19, n_per_group=45000, alpha=0.05, power=0.8)
    assert 0.005 < result["mde_abs"] < 0.01
    assert 0.02 < result["mde_rel"] < 0.06
    assert result["n_per_group"] == 45000


def test_mde_increases_when_n_decreases() -> None:
    large_n = mde_two_proportions(baseline_rate=0.19, n_per_group=50000)
    small_n = mde_two_proportions(baseline_rate=0.19, n_per_group=5000)
    assert small_n["mde_abs"] > large_n["mde_abs"]


def test_mde_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        mde_two_proportions(baseline_rate=0.0, n_per_group=1000)
    with pytest.raises(ValueError):
        mde_two_proportions(baseline_rate=0.2, n_per_group=0)


def test_required_sample_size_round_trip() -> None:
    baseline = 0.19
    mde = 0.01
    n = required_sample_size_two_proportions(baseline_rate=baseline, mde_abs=mde)
    solved = mde_two_proportions(baseline_rate=baseline, n_per_group=n)
    assert solved["mde_abs"] <= mde + 0.0002
