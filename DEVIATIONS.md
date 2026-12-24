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
