import numpy as np
import pytest

from rupeequote import breach

# Mon 1 Jun 2026 .. ; fixing days skip the weekend and a holiday (Fri 5 Jun)
D = np.array(["2026-06-01", "2026-06-02", "2026-06-03", "2026-06-04", "2026-06-08", "2026-06-09",
              "2026-06-10", "2026-06-11"], dtype="datetime64[D]")
R = np.array([100.0, 100.0, 101.0, 103.0, 100.0, 104.0, 100.0, 100.0])


def test_known_breaches_and_threshold_identity():
    # m=3%, s=1%: breach when r_d > 100 * 1.03 / 1.01 = 101.98
    a, last, over = breach.quote_outcomes(D, R, [1], [3], 0.03, 0.01)  # window 2..4 Jun: 100, 101, 103
    assert a[0] and last[0] and over[0] == pytest.approx(103 * 1.01 - 103)
    a, last, _ = breach.quote_outcomes(D, R, [1], [2], 0.03, 0.01)  # 2..3 Jun: 100, 101
    assert not a[0] and not last[0]
    for m, s in [(0.02, 0.005), (0.05, 0.015)]:
        for v in [1, 3, 9]:
            want = (R[1:1 + 3] / R[0] > (1 + m) / (1 + s)).any() if v == 3 else None
            if want is not None:
                assert breach.quote_outcomes(D, R, [1], [v], m, s)[0][0] == want


def test_quote_day_counts_and_holiday_gap():
    a, *_ = breach.quote_outcomes(D, R, [3], [1], 0.01, 0.0)  # quote on 4 Jun at r0=101: 103 > 102.01
    assert a[0]
    # quote 4 Jun, 4 days: 4..7 Jun covers only fix 4 Jun (5 Jun holiday, weekend)
    _, last, _ = breach.quote_outcomes(D, R, [3], [4], 0.05, 0.0)
    assert not last[0]
    a, last, _ = breach.quote_outcomes(D, R, [4], [2], 0.03, 0.0)  # 8..9 Jun vs r0=103: 100, 104 -> no
    assert not a[0]


def test_window_past_data_end_raises():
    with pytest.raises(ValueError):
        breach.quote_outcomes(D, R, [6], [5], 0.03, 0.01)


def test_episodes():
    assert breach.episodes([0, 1, 1, 0, 1, 0, 0, 1]) == 3
    assert breach.episodes([1, 1]) == 1 and breach.episodes([]) == 0
