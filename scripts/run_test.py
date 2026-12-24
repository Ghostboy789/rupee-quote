"""The one pre-registered test (ANALYSIS_PLAN.md). Runs once: refuses if results/test_results.json exists."""
import json
import sys

import numpy as np

from rupeequote import bootstrap, breach, calibrate, data, rule

SMOKE = "--smoke" in sys.argv  # same code on calibration dates, output to the internal folder; reads no test outcome
OUT = data.ROOT.parent / "rupee-quote-internal" / "smoke_calibration.json" if SMOKE else \
    data.ROOT / "results" / "test_results.json"
if OUT.exists() and not SMOKE:
    sys.exit(f"{OUT.name} exists: the test has already been run once")

frozen = json.loads((data.ROOT / "results" / "frozen_params.json").read_text())
d, r = data.load()
assert frozen["series_sha256"] == json.loads(data.SNAPSHOT.read_text())["series_sha256"], "data changed"
assert frozen["code_sha256"] == calibrate.code_hash(), "frozen code changed since calibration"
L, N = frozen["chosen_L"], frozen["N"]

if SMOKE:
    keep = d <= data.CAL_CUTOFF
    d, r = d[keep], r[keep]
idx = breach.quote_indices(d, *(data.CAL if SMOKE else data.TEST))
assert len(idx) == (1855 if SMOKE else 1978), len(idx)
v = rule.offered_days(r, idx, L, N)
GRID = [(m, s) for m in (0.02, 0.03, 0.05) for s in (0.005, 0.01, 0.015)]


def outcomes(days, m, s):
    return breach.quote_outcomes(d, r, idx, days, m, s)


cells = []
for m, s in GRID:
    b_any, b_last, b_over = outcomes(N, m, s)
    c_any, c_last, c_over = outcomes(v, m, s)
    cells.append({"m": m, "s": s, "threshold": (1 + m) / (1 + s), **bootstrap.delta_ci(b_any, c_any, 63),
                  "base_last_day_rate": float(b_last.mean()), "cand_last_day_rate": float(c_last.mean()),
                  "base_overrun_per_100": float(b_over[b_any].mean()) if b_any.any() else None,
                  "cand_overrun_per_100": float(c_over[c_any].mean()) if c_any.any() else None,
                  "base_episodes": breach.episodes(b_any), "cand_episodes": breach.episodes(c_any),
                  "_b": b_any, "_c": c_any})
P = next(c for c in cells if (c["m"], c["s"]) == (frozen["m"], frozen["s"]))

gates = {"1_fair_offer_mean_days_ge_29.5": bool(v.mean() >= 29.5),
         "2_rel_reduction_ge_15pct": bool(P["rel_reduction"] is not None and P["rel_reduction"] >= 0.15),
         "3_delta_ci_lower_gt_0": bool(P["delta_ci"][0] > 0)}
verdict = "PASS" if all(gates.values()) else "FAIL"

years = d[idx].astype("datetime64[Y]").astype(int) + 1970
by_year = [{"year": int(y), "quotes": int((years == y).sum()), "base_rate": float(P["_b"][years == y].mean()),
            "cand_rate": float(P["_c"][years == y].mean()), "cand_mean_days": float(v[years == y].mean())}
           for y in np.unique(years)]
matched_days = int(np.floor(v.mean() + 0.5))
mb = outcomes(matched_days, frozen["m"], frozen["s"])[0]

res = {
    "verdict": verdict, "gates": gates, "chosen_L": L, "N": N,
    "test_period": [str(d[idx[0]]), str(d[idx[-1]])], "quote_dates": len(idx),
    "primary": {k: P[k] for k in P if not k.startswith("_")},
    "primary_block_126": bootstrap.delta_ci(P["_b"], P["_c"], 126),
    "offered_days": {"mean": float(v.mean()), "min": int(v.min()), "max": int(v.max()),
                     "quartiles": [float(x) for x in np.percentile(v, [25, 50, 75])],
                     "at_floor": int((v == rule.VMIN).sum()), "at_cap": int((v == rule.VMAX).sum())},
    "secondary_matched_baseline": {"days": matched_days, "breach_rate": float(mb.mean()),
                                   **{k: bootstrap.delta_ci(mb, P["_c"], 63)[k]
                                      for k in ("delta_pp", "delta_ci", "rel_reduction", "rel_ci")}},
    "by_year": by_year,
    "grid": [{k: c[k] for k in c if not k.startswith("_")} for c in cells],
    "frozen_params_code_sha256": frozen["code_sha256"],
}
OUT.write_text(json.dumps(res, indent=2) + "\n")
np.savetxt(OUT.with_suffix(".csv") if SMOKE else data.ROOT / "results" / "test_offered_days.csv",
           np.c_[d[idx].astype(str), v, P["_b"].astype(int), P["_c"].astype(int)],
           fmt="%s", delimiter=",", header="date,cand_days,base_breach,cand_breach", comments="")
print(json.dumps({k: res[k] for k in ("verdict", "gates", "primary", "primary_block_126", "offered_days",
                                      "secondary_matched_baseline")}, indent=2))
