"""Paired circular moving-block bootstrap over consecutive quote dates."""
import numpy as np

SEED, REPS = 20261222, 10_000


def draws(n: int, block: int, reps: int, rng):
    """reps rows of n indices built from whole circular blocks of consecutive dates."""
    k = -(-n // block)
    starts = rng.integers(0, n, (reps, k))
    return ((starts[:, :, None] + np.arange(block)) % n).reshape(reps, k * block)[:, :n]


def delta_ci(base, cand, block: int, reps: int = REPS, seed: int = SEED, chunk: int = 1000) -> dict:
    """Delta = base rate - cand rate (percentage points) and relative reduction, with 95% percentile intervals.

    The same seed gives the same resampled dates for every call, so all grid cells share their draws.
    """
    base, cand = np.asarray(base, float), np.asarray(cand, float)
    rng = np.random.default_rng(seed)
    d, rel = [], []
    for start in range(0, reps, chunk):
        idx = draws(base.size, block, min(chunk, reps - start), rng)
        b, c = base[idx].mean(1), cand[idx].mean(1)
        d.append(100 * (b - c))
        rel.append(np.where(b > 0, (b - c) / np.where(b > 0, b, 1), np.nan))
    d, rel = np.concatenate(d), np.concatenate(rel)
    pb, pc = base.mean(), cand.mean()
    return {"base_rate": float(pb), "cand_rate": float(pc), "delta_pp": float(100 * (pb - pc)),
            "delta_ci": [float(x) for x in np.percentile(d, [2.5, 97.5])],
            "rel_reduction": float((pb - pc) / pb) if pb else None,
            "rel_ci": [float(x) for x in np.nanpercentile(rel, [2.5, 97.5])], "block": block, "reps": reps}
