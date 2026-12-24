"""Choose the volatility lookback L on the calibration period only (ANALYSIS_PLAN.md, 'Tuning')."""
import hashlib

import numpy as np

from rupeequote import breach, data, rule

LOOKBACKS, DEFAULT_L, N, M, S = (20, 60, 120), 60, 30, 0.03, 0.01
FROZEN_FILES = ("rupeequote/data.py", "rupeequote/breach.py", "rupeequote/rule.py", "rupeequote/calibrate.py")


def code_hash() -> str:
    h = hashlib.sha256()
    for f in FROZEN_FILES:
        h.update((data.ROOT / f).read_bytes())
    return h.hexdigest()


def calibrate(dates: np.ndarray, rates: np.ndarray) -> dict:
    if dates.max() > data.CAL_CUTOFF:
        raise ValueError("calibration must not see rates after 2018-12-31")
    idx = breach.quote_indices(dates, *data.CAL)
    base = breach.quote_outcomes(dates, rates, idx, N, M, S)[0]
    rows = []
    for lb in LOOKBACKS:
        v = rule.offered_days(rates, idx, lb, N)
        b = breach.quote_outcomes(dates, rates, idx, v, M, S)[0]
        rows.append({"L": lb, "mean_days": round(float(v.mean()), 3), "breaches": int(b.sum()),
                     "breach_rate": round(float(b.mean()), 4), "episodes": breach.episodes(b),
                     "matched": bool(v.mean() >= N - 0.5)})  # one-sided: DEVIATIONS.md #2
    ok = [r for r in rows if r["matched"]]
    best = min(r["breaches"] for r in ok) if ok else None
    tied = [r["L"] for r in ok if r["breaches"] == best]
    chosen = (DEFAULT_L if DEFAULT_L in tied else tied[0]) if tied else None
    return {"quote_dates": len(idx), "first": str(dates[idx[0]]), "last": str(dates[idx[-1]]),
            "baseline": {"days": N, "breaches": int(base.sum()), "breach_rate": round(float(base.mean()), 4),
                         "episodes": breach.episodes(base)},
            "candidates": rows, "chosen_L": chosen}
