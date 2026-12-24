# Analysis plan (pre-registered)

Committed 25 Dec 2026 as the first commit of this repository, before any code was written and before any quote, breach or policy result was computed on the test period. Everything below is fixed. Changes after this commit go in `DEVIATIONS.md`.

The user is an illustrative Pune auto-parts importer that buys parts in euros and quotes a fixed rupee price. No real company data is used. Rates: ECB euro reference rates (rupees per euro), snapshot of `eurofxref-hist.zip` last modified 21 Dec 2026, CSV SHA-256 `67eb55c817abd7909637e3e6898f1d394547fa5c8f0525540302f9ede260af76`, INR from 2 Jan 2009 (earlier ECB rupee rates are flagged indicative).

## Breach definition and timing

**Breach, exactly.** `r_d` is the ECB reference rate, rupees per euro, on day `d`. A quote issued on date `t` uses `r0` = the latest ECB rate published *before* `t`. The quote price is `P = E × r0 × (1 + m)`. If the customer accepts on day `d` and the importer pays on day `d`, the rupee cost is `E × r_d × (1 + s)`. Day `d` breaches when

`E × r_d × (1 + s) > P`, which simplifies to `r_d / r0 > (1 + m) / (1 + s)`.

The euro amount cancels; the spread eats into the buffer. A quote with validity `V` **breaches** if any ECB fixing day from `t` to `t + V − 1` (calendar days) breaches: the importer cannot know when the customer accepts, so a quote only "stands" if every possible acceptance day is safe. Secondary: acceptance on the window's last fixing day.

**Timing assumptions.**
- The ECB sets the rate about 14:10 CET and publishes about 16:00 CET each working day except TARGET closing days (ECB reference-rate page). That is 19:30–20:30 IST, after Indian business hours, so on date `t` only the previous fix is known.
- Acceptance and payment happen on the same day, and only on ECB fixing days. Indian bank holidays are ignored.
- The ECB fix of day `d` is a proxy for the importer's rate that day; the ECB says its rates are for information only. The second-source check below measures the gap.

## What was seen before this commit

**Already seen (disclosed).** While checking the data I printed daily log-return standard deviations of 0.0063 (2009–12), 0.0061 (2013–18) and 0.0045 (2019–26), and the series low (56.065, 8 Jun 2010) and high (112.317, 20 May 2026). No quote, breach or policy result was computed on test dates; breach rates below are calibration-only.

## Pre-registered analysis plan
**Periods (quote dates are ECB fixing days).**
- Burn-in: Jan 2009 to Jun 2011, for trailing windows only.
- Calibration: 1 Jul 2011 to 28 Sep 2018, 1,855 quote dates. Windows of up to 90 days all end by 31 Dec 2018.
- Embargo: quote dates 29 Sep to 31 Dec 2018 are not used.
- Test, untouched: 2 Jan 2019 to 22 Sep 2026, 1,978 quote dates. Every 90-day window closes by 21 Dec 2026.

**Baseline.** A fixed validity of `N = 30` days on every quote.

**Candidate: equal risk per quote.** For a random walk with daily volatility `σ`, the chance of crossing a threshold within `V` days depends on `σ²V`; equal risk per quote gives `V ∝ 1/σ²`:

`V_t = clip(c_t / σ_t², 7, 90)`, rounded to whole days.

- `σ_t` = standard deviation of daily log changes over the last `L` fixes up to and including the fix before `t`.
- `c_t` is solved on each quote date so that `clip(c_t / σ_s², 7, 90)` averaged over the previous 500 quote dates `s` equals `N`: past volatilities only, never past breaches, so the match to 30 days needs no look-ahead.
- Once the average is matched the buffer drops out of the rule; it still decides which quotes breach.
- 7 and 90 days are judgement calls.

**Tuning, calibration only.** Choose `L` from {20, 60, 120} by lowest calibration breach rate in the primary cell, provided the calibration mean of offered days is within 0.5 days of 30. Ties go to 60. Write `L` and the code hash to `frozen_params.json` and commit it before the test script exists.

**Primary cell.** `N = 30`, buffer `m = 3%`, spread `s = 1%`. Breach threshold: `1.03 / 1.01 = 1.0198`. On calibration dates the baseline breaches in 775 of 1,855 quotes (41.8%), counting the quote day, which form 85 separate runs of consecutive breaching quote dates.

**Statistic.** `Δ = baseline breach rate − candidate breach rate` over the same test quote dates, in percentage points. Also the relative reduction `Δ / baseline rate`.

**95% interval.** Paired moving-block bootstrap over test quote dates: 10,000 resamples, circular blocks of 63 consecutive quote dates, seed 20261222, percentile interval.
- Why 63: a 90-day window spans 61 to 65 fixing days (median 64). Quotes closer than that share acceptance days, so their outcomes move together; blocks that long keep the overlaps inside a block.
- A 126-date block run is reported; it does not change the verdict.

**Pass rule.** The candidate passes only if all three hold on the test period:
1. **Fair offer:** mean offered days at least 29.5, so it cannot win by offering shorter quotes. More days only makes winning harder.
2. **Practical margin:** relative breach reduction at least **15%**. A judgement, not a sourced figure: a smaller cut is not worth a sales desk quoting a different validity every day.
3. **Not chance:** the lower end of the 95% interval for `Δ` is above zero.

Anything else is **FAIL**, naming the failed condition.

**Sensitivity grid, declared now.** Buffer `m` ∈ {2%, 3%, 5%} × spread `s` ∈ {0.5%, 1.0%, 1.5%}, all at `N = 30`.
Only `(1 + m)/(1 + s)` matters, so these are 9 thresholds from 1.0049 to 1.0448; calibration baseline breach rates run from 10.3% (5%, 0.5%) to 75.4% (2%, 1.5%). Each cell reports `Δ`, its interval and both rates. The grid is descriptive and cannot turn a FAIL into a PASS.

**Secondary, reported either way:** last-day breach rate; rupee overrun per ₹100 of reference cost; separate breach episodes; the candidate's spread of offered days; breach rates by test year.

**If it fails.** `RESULTS.md` and the site's first screen say "Pre-registered test: failed", with the failed condition, `Δ`, interval, grid and the years the candidate lost. No parameter changes and no re-run; later ideas go under "Exploratory, after the test". The fixed-validity replay is still useful on its own.

**Second-source check.** RBI EUR rates for June of each year 2009–2026 against same-day ECB. Expectation: median absolute difference 0.5% or less. A miss or an empty month is reported as such; ECB stays. It describes the proxy and does not gate the test.

**Deviations.** Later changes go in `DEVIATIONS.md`: date, reason, whether test outcomes were seen.

## Leakage guards
- **No future rates.**
  - `r0` and `σ_t` use only fixes published before quote date `t`.
  - A test scrambles every rate after `t` and asserts `V_t` is unchanged.
- **No tuning on test.**
  - The calibration function receives a series cut at 31 Dec 2018 and raises an error on any later date.
  - `frozen_params.json` is committed before `run_test.py` is written.
  - `run_test.py` refuses to run if `results/test_results.json` already exists, so the test is one-shot.
- **`c_t` matching** uses past offered days only, never past breaches.
- **Overlapping windows.** Block bootstrap as above; breach episodes reported next to quote counts, so 1,978 quote dates are not read as 1,978 independent trials.
- **Snapshot.** Scripts check the data hash first.

## Implementation details fixed now

- Daily log change = `ln(r_i / r_(i-1))` between consecutive ECB fixing days; gaps are not scaled.
- `σ_t` is the sample standard deviation (ddof 1) of the last `L` daily log changes, the newest ending at the fix before `t`.
- `c_t` solves `mean over the previous 500 quote dates s of clip(c / σ_s², 7, 90) = N` on unrounded values (bisection; the left side rises with `c`). Then `V_t = round(clip(c_t / σ_t², 7, 90))`, halves rounded up.
- Quote dates are all ECB fixing days in a period. The acceptance window for validity `V` is fixing days `d` with `t ≤ d ≤ t + V − 1` calendar days.
- Overrun per ₹100 of reference cost on a breaching quote = `100 × max over the window of (r_d × (1 + s) − r0 × (1 + m)) / r0`.
- The tuning condition "mean offered days within 0.5 of 30" uses rounded offered days.
- Bootstrap: circular moving blocks of consecutive test quote dates, the same resampled dates for both policies; `Δ` and relative reduction recomputed per resample; 2.5th and 97.5th percentiles. Gate 2 uses the full-sample point estimate.
- Second-source check: RBI archive EUR rows for 1–30 June each year 2009–2026, compared with same-day ECB values as `|ECB / RBI − 1|`.
