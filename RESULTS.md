# Results: pre-registered test **FAILED**

The one test run on 2 Jan 2019 – 22 Sep 2026 used 1,978 quote dates, the parameters frozen on 2011–2018 (L = 20) and the pass rule in `ANALYSIS_PLAN.md`. All numbers come from `results/test_results.json`. Three deviations from the plan are logged in `DEVIATIONS.md`. The third is that the run was triggered by the test suite, not by hand; it was not repeated.

## Primary cell: buffer 3%, spread 1%, usual validity 30 days

| | Fixed 30 days | Volatility rule |
|---|---|---|
| Quotes breached (any day in window) | 30.2% | 27.0% |
| Breached if accepted on the last day | 19.0% | 16.6% |
| Mean overrun on its own breaching quotes, per ₹100 of cost | ₹1.46 | ₹1.27 |
| Separate breach episodes | 82 | 88 |
| Mean days offered | 30 | 32.1 |

- **Difference:** 3.2 percentage points fewer breaches. The 95% block-bootstrap interval runs from −2.5 to 9.1. With blocks of 126 dates it runs from −3.3 to 10.3.
- **Relative reduction:** 10.6% (interval −9.9% to 26.7%).

| Pre-registered gate | Needed | Got | |
|---|---|---|---|
| 1. Fair offer | mean days ≥ 29.5 | 32.1 | pass |
| 2. Practical margin | relative reduction ≥ 15% | 10.6% | **fail** |
| 3. Not chance | lower 95% bound of the difference > 0 | −2.5 pp | **fail** |

**Verdict: FAIL.**
- The rule breached less often while offering about two more days on average.
- But the cut was smaller than the 15% set in advance, and the interval includes zero.
- The data cannot tell this rule apart from a fixed 30 days.

## What the failure looks like

- **By year, the rule won in four years and lost in four:**
  - Won: 2021 (12.0% vs 14.7%), 2022 (17.5% vs 37.7%), 2025 (35.7% vs 52.9%) and 2026 (24.3% vs 31.4%). The big wins, 2022 and 2025, came when it cut validity to about 16 and 21 days.
  - Lost: 2019 (29.0% vs 18.0%), 2020 (39.7% vs 39.3%), 2023 (38.8% vs 33.3%) and 2024 (18.4% vs 14.5%).
  - Long offers cut both ways. About 44 days in 2021 won. About 41–44 days in 2019 and 2024 lost when the rupee moved.
- **The sensitivity grid points the same way.** The rule's breach rate is lower in all 9 buffer and spread cells. Only one cell has an interval that excludes zero: a 5% buffer with a 0.5% spread, 5.1% vs 2.8% (difference 2.2 pp, interval 0.2 to 4.8). The grid is descriptive and cannot change the verdict.
- **Secondary, matched days (deviation 2):** a fixed 32 days, the rule's own average, breaches 32.0%. Against that, the rule's reduction is 15.5%, but the interval (−0.7 to 10.9 pp) still includes zero.

| Buffer | Spread | Fixed 30 | Rule | Difference (95% interval) |
|---|---|---|---|---|
| 2% | 0.5% | 41.6% | 37.9% | 3.7 pp (−1.8 to 9.5) |
| 2% | 1.0% | 55.8% | 52.8% | 2.9 pp (−1.8 to 7.6) |
| 2% | 1.5% | 71.6% | 69.9% | 1.7 pp (−2.3 to 5.7) |
| 3% | 0.5% | 21.6% | 17.7% | 3.9 pp (−1.3 to 9.6) |
| 3% | 1.0% | 30.2% | 27.0% | 3.2 pp (−2.5 to 9.1) |
| 3% | 1.5% | 42.0% | 38.3% | 3.7 pp (−1.9 to 9.4) |
| 5% | 0.5% | 5.1% | 2.8% | 2.2 pp (0.2 to 4.8) |
| 5% | 1.0% | 8.0% | 5.6% | 2.4 pp (−0.9 to 6.5) |
| 5% | 1.5% | 11.7% | 8.5% | 3.2 pp (−0.9 to 7.9) |

## Context and limits

- **In-sample:** on its own tuning period the frozen rule cut breaches by 9.9% (37.6% vs 41.8%). That is also short of 15%.
- **Effective sample:** the 1,978 quote dates form only about 80–90 separate breach episodes. This is why the interval is wide.
- **Rate used:** the ECB reference rate stands in for the importer's bank rate. On June days in 2009–2026, India's reference rate (RBI archive) differed from it by a median of 0.19% (318 days; June 2019–2021 returned no rows). See `results/crosscheck.json`.
- **Holidays:** Indian bank holidays are ignored, and so is drift in the rupee.
- **Overruns:** each policy's mean overrun is taken over its own breaching quotes, so the two averages cover different dates.

## What would change this conclusion

A longer, independent test period, or real acceptance dates from an importer, could. Re-tuning on 2019–2026 could not, because that period has now been used.
