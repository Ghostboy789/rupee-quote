import numpy as np
import pytest

from rupeequote import rule


def series(n=900, seed=1):
    g = np.random.default_rng(seed)
    vol = np.where(np.arange(n) % 300 < 150, 0.004, 0.009)
    return 80 * np.exp(np.cumsum(g.normal(0, vol)))


def test_sigma_uses_only_earlier_fixes():
    r = series()
    s = rule.sigma(r, 700, 60)
    r2 = r.copy()
    r2[700:] = np.random.default_rng(9).uniform(1, 500, r2[700:].size)
    assert rule.sigma(r2, 700, 60) == s
    assert s == pytest.approx(np.std(np.diff(np.log(r[639:700])), ddof=1))


def test_future_scramble_leaves_offered_days_unchanged():
    r = series()
    idx = np.arange(700, 720)
    v = rule.offered_days(r, idx, 60)
    for t in [700, 710, 719]:
        r2 = r.copy()
        r2[t:] = np.random.default_rng(t).uniform(1, 500, r2[t:].size)
        assert rule.offered_days(r2, [t], 60)[0] == v[t - 700]


def test_c_matches_average_and_clip():
    w = 1 / np.random.default_rng(3).uniform(0.003, 0.012, 500) ** 2
    c = rule.solve_c(w, 30)
    assert np.clip(c * w, 7, 90).mean() == pytest.approx(30, abs=1e-6)
    v = rule.offered_days(series(), np.arange(700, 900), 60)  # calm until 750, then 2.25x the variance
    assert v.min() >= 7 and v.max() <= 90 and v[:40].mean() > 2 * v[-40:].mean()
    # steady volatility: the ex-ante match averages 30 days (one series alone wanders by about 1.5)
    means = [rule.offered_days(80 * np.exp(np.cumsum(np.random.default_rng(k).normal(0, 0.006, 1700))),
                               np.arange(700, 1700, 3), 60).mean() for k in range(8)]
    assert abs(np.mean(means) - 30) < 1


def test_not_enough_history():
    with pytest.raises(ValueError):
        rule.sigma(series(), 60, 60)
