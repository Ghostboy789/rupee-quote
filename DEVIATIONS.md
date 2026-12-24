# Deviations from ANALYSIS_PLAN.md

Each entry: date, what changed, why, and whether any test-period outcome had been seen.

## 1. Data snapshot verified by content, not by the full-file hash (25 Dec 2026)

- **Plan:** use the 22 Dec 2026 download of `eurofxref-hist.zip` (CSV SHA-256 `67eb55c8…60af76`).
- **What happened:** that download sat in a scratch folder that was cleared before the build began. On 25 Dec the ECB file had been updated (last-modified 24 Dec 2026) and carries two more days, so its full-file hash differs (`c3d85b60…b627`).
- **What was done:** the INR series was cut at 21 Dec 2026, the plan's last date, and pinned as `data/inr_eur_ecb.csv` (SHA-256 in `data/snapshot.json`). Checks against what was recorded from the 22 Dec copy all match:
  - 4,602 rates from 2 Jan 2009 to 21 Dec 2026; first 67.125, last 98.906;
  - every value equals the ECB data API;
  - the series low (56.065, 8 Jun 2010) and high (112.317, 20 May 2026);
  - daily log-change standard deviations of 0.0063, 0.0061 and 0.0045 for the three periods;
  - the calibration baseline count of 775 breaches in 1,855 quotes with 85 episodes, and grid rates of 10.3% and 75.4% at the two edges.
- **What remains unproven:** byte-for-byte identity with the 22 Dec copy.
- **Test outcomes seen:** none.

## 2. Calibration day-match made one-sided (25 Dec 2026)

- **Plan:** in tuning, a lookback `L` qualifies only if its calibration mean of offered days is within 0.5 of 30. If none qualifies, widen the 7–90 clip; if that fails, report and stop.
- **What happened:** no lookback qualified. Calibration means were 32.30 (L = 20), 32.69 (60) and 32.86 (120) days. Widening the clip to 3–120 or 1–180 moved them by at most 0.06 days, because the clip binds on at most 2.2% of quotes. The overshoot comes from volatility drifting down across 2011–2018: each day's scale is set from the previous 500 quote dates, which were rougher.
- **Change:** the condition is now one-sided, a calibration mean of at least 29.5 days. This matches test gate 1, which is one-sided because offering more days only makes it harder to have fewer breaches. Decided by the project owner on 25 Dec 2026.
- **Effect:** all three lookbacks qualify, and L = 20 has the fewest calibration breaches: 698 of 1,855 (37.6%), against 775 (41.8%) for fixed 30 days.
- **Unchanged:** the test pass rule, all three gates, the margin, the interval method, the grid and the stop on test.
- **Added secondary, declared before the test:** because the candidate may again offer more than 30 days on average, the test also reports a fixed-validity baseline at the candidate's test-period mean offered days (rounded). That mean depends only on rates known on each quote date. This is descriptive and does not change pass or fail.
- **Test outcomes seen:** none.

## 3. The one test run was triggered by the test suite, not by hand (25 Dec 2026, 00:59 IST)

- **Plan:** run `scripts/run_test.py` once, deliberately, after an independent review of the script.
- **What happened:** pytest collects files named `*_test.py`, so `make check` imported `scripts/run_test.py` and ran the real test during collection. pytest captured its output, so nothing was shown. The results were written at 00:59:34 and committed with the script in `b0434ad`. The planned review then ran on the committed script. It found nothing that would change the verdict and flagged the accidental run.
- **Why the run stands:** it used the frozen parameters and code (both hashes checked inside the script), the pinned data and the fixed seed, and the script has not changed since. It is the one run. It was not repeated, and no output was read before this entry was written.
- **Fix:** `pyproject.toml` now limits pytest to `tests/`.
- **Test outcomes seen before this entry:** none.
