"""Breach of a fixed rupee quote, as defined in ANALYSIS_PLAN.md.

Quote on fixing day index i: r0 = rate of fix i-1 (the last one published before the quote).
Acceptance days: fixing days d with t <= d <= t + V - 1 calendar days.
Day d breaches when r_d * (1 + s) > r0 * (1 + m).
"""
import numpy as np


def window_end(dates: np.ndarray, i: int, v: int) -> int:
    """Exclusive end index of quote i's acceptance window; raises if the window runs past the data."""
    last_day = dates[i] + np.timedelta64(int(v) - 1, "D")
    if last_day > dates[-1]:
        raise ValueError(f"window of quote {dates[i]} ({v} days) runs past the data")
    return int(np.searchsorted(dates, last_day, side="right"))


def quote_outcomes(dates, rates, idx, days, m, s):
    """For quote indices idx with validity days: any-day breach, last-day breach, worst overrun per Rs 100.

    Overrun = 100 * max over the window of (r_d (1+s) - r0 (1+m)) / r0; positive only when breached.
    """
    idx = np.asarray(idx)
    days = np.broadcast_to(np.asarray(days), idx.shape)
    anyb = np.zeros(idx.shape, bool)
    lastb = np.zeros(idx.shape, bool)
    over = np.zeros(idx.shape)
    for k, (i, v) in enumerate(zip(idx, days)):
        if i < 1:
            raise ValueError("a quote needs an earlier fix")
        r0 = rates[i - 1]
        w = rates[i : window_end(dates, i, v)]
        cost, price = w * (1 + s), r0 * (1 + m)
        anyb[k] = (cost > price).any()
        lastb[k] = cost[-1] > price
        over[k] = 100 * (cost.max() - price) / r0
    return anyb, lastb, over


def episodes(b) -> int:
    """Number of runs of consecutive breaching quote dates."""
    b = np.asarray(b, bool)
    return int(b[0] + np.sum(b[1:] & ~b[:-1])) if b.size else 0


def quote_indices(dates, lo, hi) -> np.ndarray:
    return np.flatnonzero((dates >= lo) & (dates <= hi))
