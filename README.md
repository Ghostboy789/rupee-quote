# How long can a rupee quote stand?

An importer buys a part in euros and promises a garage a fixed rupee price for some number of days. If the rupee weakens before the garage accepts, the margin goes. This project asks whether a validity rule that uses only exchange rates known on the quote date can cause fewer of those margin breaches than a fixed 30 days, while offering at least as many days on average.

**Result: the pre-registered test failed.** Site: [rupee-quote.vercel.app](https://rupee-quote.vercel.app)

On 1,978 quote dates from 2 Jan 2019 to 22 Sep 2026:

| | Fixed 30 days | Volatility rule |
|---|---|---|
| Quotes breached | 30.2% | 27.0% |
| Mean days offered | 30 | 32.1 |

The difference is 3.2 percentage points (95% block-bootstrap interval −2.5 to 9.1), a 10.6% relative cut. The pass bar, set in advance, needed a 15% cut and an interval above zero. Details: [`RESULTS.md`](RESULTS.md).

The importer is illustrative. No company data is used.

## What was tested

- **Breach.** A quote on date *t* is priced off *r₀*, the last ECB EUR/INR reference rate published before *t*, with a margin buffer *m*. It breaches if, on any ECB fixing day from *t* to *t* + days − 1, `r_d × (1 + spread) > r₀ × (1 + m)`. This is the rupee cost of the euro invoice plus the bank's spread on the day the garage might accept.
- **Baseline.** A fixed 30 days.
- **Candidate.** Equal breach risk per quote: days = `c / σ²`, clipped to 7–90.
  - σ is the standard deviation of the last 20 daily log changes.
  - *c* is reset each day so that the previous 500 quote dates would have averaged 30 days.
- **Periods.**
  - Tuning: 2011-07-01 to 2018-09-28, with rates after 2018 hidden from the code.
  - Test, run once: 2019-01-02 to 2026-09-22.
- **Interval.** Paired circular block bootstrap, blocks of 63 quote dates, 10,000 resamples.

Everything above was committed in [`ANALYSIS_PLAN.md`](ANALYSIS_PLAN.md) as the first commit, before any code. Three deviations are logged in [`DEVIATIONS.md`](DEVIATIONS.md):

1. The data snapshot was re-downloaded and verified by content.
2. The tuning day-match was made one-sided.
3. The one test run was set off by the test suite rather than by hand. It was not repeated.

## Run it

Python 3.12 via [uv](https://docs.astral.sh/uv/) and Node 22 (for one parity test). On a Mac:

```bash
make all          # env + ruff + 16 tests + rebuild site/index.html from committed results
python3 -m http.server -d site 8000   # then open http://localhost:8000
```

Other targets:
- `make data` re-downloads the ECB file, keeps rates to 21 Dec 2026 and refuses any series that differs from the pinned hash.
- `make crosscheck` re-queries the RBI archive.
- `make calibrate` rebuilds `results/frozen_params.json` identically.
- `make test-run` refuses to run, because the test has been run.

## Layout

```
ANALYSIS_PLAN.md   pre-registration (first commit)
DEVIATIONS.md      every change after it
RESULTS.md         the test result, pass or fail
data/              pinned ECB INR series, snapshot hashes, ECB data-API comparison
rupeequote/        data, breach, rule, calibrate (hash-frozen), bootstrap, crosscheck
scripts/           fetch_data, crosscheck, run_calibration, run_test (one-shot), build_site
results/           frozen_params.json, test_results.json, test_offered_days.csv, crosscheck.json
site/              static page: index.html, style.css, rq.js (same maths as Python), app.js
tests/             unit tests, look-ahead tests, bootstrap coverage, JS–Python parity
```

## Sources and terms

- **Rates:** [ECB euro foreign exchange reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), INR from 2 Jan 2009. Earlier rupee values are flagged indicative. The ECB says the rates are for information only and discourages using them for transactions. Its terms allow free reuse with the ECB cited as source. Every figure here is derived from them by this project.
- **Cross-check:** [RBI reference-rate archive](https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx). On 318 June days in 2009–2026, the median gap to ECB was 0.19%. Since July 2018 the reference rate has been computed by FBIL. FBIL's reuse terms were not checked, so only summary differences are published here.

## Limits

- The ECB rate stands in for the importer's bank rate.
- Indian bank holidays and the rupee's drift are ignored.
- Acceptance dates are unknown, so a quote is counted as breached if any possible acceptance day breaches.
- The 1,978 test dates contain only about 80–90 separate breach episodes, so intervals are wide.

Medhansh Shekhawat · portfolio project · not financial advice.
