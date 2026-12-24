"""Candidate validity rule: equal breach risk per quote, V_t = round(clip(c_t / sigma_t^2, 7, 90)).

sigma_t: sample sd of the last L daily log changes, the newest ending at the fix before the quote.
c_t: solved so that clip(c / sigma_s^2, 7, 90), averaged over the previous 500 quote dates s, equals N.
Only rates published before each quote are read.
"""
import numpy as np

VMIN, VMAX, HISTORY = 7, 90, 500


def sigma(rates: np.ndarray, i: int, lookback: int) -> float:
    """Volatility known on quote index i: changes ln(r_k / r_(k-1)) for k = i-L .. i-1."""
    if i - lookback < 1:
        raise ValueError("not enough history")
    x = np.diff(np.log(rates[i - lookback - 1 : i]))
    return float(np.std(x, ddof=1))


def solve_c(w: np.ndarray, n: float) -> float:
    """c with mean(clip(c * w, VMIN, VMAX)) = n, by bisection on log c (left side rises with c)."""
    lo, hi = np.log(VMIN / w.max()), np.log(VMAX / w.min())
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if np.clip(np.exp(mid) * w, VMIN, VMAX).mean() < n else (lo, mid)
    return float(np.exp((lo + hi) / 2))


def offered_days(rates: np.ndarray, idx, lookback: int, n: float = 30) -> np.ndarray:
    """Candidate days for each quote index in idx (quote dates are all fixing days)."""
    idx = np.asarray(idx)
    first = idx.min() - HISTORY
    sig = {j: sigma(rates, j, lookback) for j in range(first, idx.max() + 1)}
    out = np.empty(idx.shape, int)
    for k, i in enumerate(idx):
        w = 1 / np.array([sig[j] for j in range(i - HISTORY, i)]) ** 2
        c = solve_c(w, n)
        out[k] = int(np.floor(np.clip(c / sig[i] ** 2, VMIN, VMAX) + 0.5))
    return out
