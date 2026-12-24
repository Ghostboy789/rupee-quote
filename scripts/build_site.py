"""Render site/index.html from the frozen data and results/test_results.json (static first; JS adds the calculator)."""
import csv
import json

import numpy as np

from rupeequote import breach, data, rule

ROOT = data.ROOT
res = json.loads((ROOT / "results" / "test_results.json").read_text())
frozen = json.loads((ROOT / "results" / "frozen_params.json").read_text())
cross = json.loads((ROOT / "results" / "crosscheck.json").read_text())
snap = json.loads(data.SNAPSHOT.read_text())
d, r = data.load()
L, N, M, S = frozen["chosen_L"], frozen["N"], frozen["m"], frozen["s"]
idx = breach.quote_indices(d, *data.TEST)
rows = list(csv.DictReader((ROOT / "results" / "test_offered_days.csv").read_text().splitlines()))
v = np.array([int(x["cand_days"]) for x in rows])
assert [x["date"] for x in rows] == [str(x) for x in d[idx]]
b_base = np.array([x["base_breach"] == "1" for x in rows])
b_cand = np.array([x["cand_breach"] == "1" for x in rows])
today_days = int(rule.offered_days(r, [len(r)], L, N)[0])
P = res["primary"]

# chart geometry (viewBox units); x spans 2019-01-01 .. 2026-12-31
W, X0, X1 = 1000, np.datetime64("2019-01-01"), np.datetime64("2027-04-01")
RATE_Y, LANE_A, LANE_B, DAYS_Y, AXIS_Y, H = (24, 168), 214, 262, (310, 362), 384, 392
span = (X1 - X0).astype(int)


def x_of(day) -> float:
    return round(W * (day - X0).astype(int) / span, 2)


shown = (d >= np.datetime64("2018-12-01"))
rmin, rmax = float(r[shown].min()) - 1, float(r[shown].max()) + 1


def y_of(rate: float) -> float:
    return round(RATE_Y[1] - (rate - rmin) / (rmax - rmin) * (RATE_Y[1] - RATE_Y[0]), 2)


rate_path = "M" + " L".join(f"{x_of(a)},{y_of(b)}" for a, b in zip(d[shown], r[shown]) if a < X1)


def ticks(mask, y0, h=26):
    return "".join(f"M{x_of(d[i])} {y0}v{h}" for i, k in zip(idx, mask) if k)


def days_path(days):
    return "M" + " L".join(f"{x_of(d[i])},{round(DAYS_Y[1] - (k - 7) / 83 * (DAYS_Y[1] - DAYS_Y[0]), 2)}"
                           for i, k in zip(idx, days))


years = "".join(f'<line x1="{x_of(np.datetime64(f"{y}-01-01"))}" x2="{x_of(np.datetime64(f"{y}-01-01"))}" '
                f'y1="{RATE_Y[0]}" y2="{AXIS_Y - 10}" class="yr"/>'
                f'<text x="{x_of(np.datetime64(f"{y}-01-01")) + 3}" y="{AXIS_Y}">{y}</text>' for y in range(2019, 2027))
rate_labels = "".join(f'<text x="{W}" y="{y_of(k) - 3}" text-anchor="end">₹{k}</text>'
                      f'<line x1="0" x2="{W}" y1="{y_of(k)}" y2="{y_of(k)}" class="hl"/>'
                      for k in range(int(rmin // 10 * 10 + 10), int(rmax), 10))

# a worked example for the static page: the 2022 quote where fixed 30 days overran most and the rule stayed safe
ex_k = max((k for k in range(len(idx)) if b_base[k] and not b_cand[k] and str(d[idx[k]]).startswith("2022")),
           key=lambda k: breach.quote_outcomes(d, r, [idx[k]], N, M, S)[2][0])
ex_i = int(idx[ex_k])


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt_date(day) -> str:
    y, m, dd = str(day).split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


def overlay(i, days_rule):
    """Static version of what app.js draws on hover: both windows, the breach line and the worst day."""
    r0, thr = r[i - 1], r[i - 1] * (1 + M) / (1 + S)
    far = d[i] + np.timedelta64(int(max(N, days_rule)), "D")
    out = [f'<rect x="{x_of(d[i])}" y="{RATE_Y[0]}" width="{x_of(far) - x_of(d[i])}" height="{RATE_Y[1] - RATE_Y[0]}" class="band"/>']
    for vv, y, lab in [(N, 176, "fixed"), (days_rule, 186, "rule")]:
        a = breach.quote_outcomes(d, r, [i], vv, M, S)[0]
        end = d[i] + np.timedelta64(int(vv), "D")
        out.append(f'<rect x="{x_of(d[i])}" y="{y}" width="{max(1.5, x_of(end) - x_of(d[i]))}" height="6" '
                   f'class="{"win" if a[0] else "win-ok"}"/>')
    end = d[i] + np.timedelta64(int(max(N, days_rule)), "D")
    out.append(f'<line x1="{x_of(d[i])}" x2="{x_of(end)}" y1="{y_of(thr)}" y2="{y_of(thr)}" class="thr"/>')
    out.append(f'<line x1="{x_of(d[i])}" x2="{x_of(d[i])}" y1="{RATE_Y[0]}" y2="{LANE_B + 26}" class="cursor"/>')
    return "".join(out), r0, thr


ov, ex_r0, ex_thr = overlay(ex_i, int(v[ex_k]))
_, _, ex_over = breach.quote_outcomes(d, r, [ex_i], N, M, S)
ex_text = (f"Example: quote of <b>{fmt_date(d[ex_i])}</b> at ₹{ex_r0:.2f} per euro, breach above ₹{ex_thr:.2f}. "
           f"Fixed, {N} days: <b class=\"bad\">breached</b>, overrun ₹{ex_over[0]:.2f} per ₹100. "
           f"Rule, {int(v[ex_k])} days: safe.")

chart = f"""<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="chart-title chart-desc" id="replay">
<title id="chart-title">Replay of 1,978 rupee quotes, 2019 to 2026</title>
<desc id="chart-desc">Top: rupees per euro. Below: one tick per quote date for fixed {N}-day quotes and for the
volatility rule; red ticks breached the {M:.0%} buffer after a {S:.0%} spread. Bottom: days the rule offered.</desc>
<g class="axis">{years}{rate_labels}</g>
<path class="rate" d="{rate_path}"/>
<text x="0" y="{LANE_A - 6}" class="lane-label">Fixed {N} days · {P["base_rate"]:.1%} breached</text>
<path class="tick-ok" id="ta-ok" d="{ticks(~b_base, LANE_A)}"/><path class="tick-bad" id="ta-bad" d="{ticks(b_base, LANE_A)}"/>
<text x="0" y="{LANE_B - 6}" class="lane-label" id="lb-label">Volatility rule · {P["cand_rate"]:.1%} breached</text>
<path class="tick-ok" id="tb-ok" d="{ticks(~b_cand, LANE_B)}"/><path class="tick-bad" id="tb-bad" d="{ticks(b_cand, LANE_B)}"/>
<text x="0" y="{DAYS_Y[0] - 6}" class="lane-label">Days the rule offered (7 to 90; mean {res["offered_days"]["mean"]:.1f})</text>
<line x1="0" x2="{W}" y1="{DAYS_Y[1] - (30 - 7) / 83 * (DAYS_Y[1] - DAYS_Y[0]):.2f}" y2="{DAYS_Y[1] - (30 - 7) / 83 * (DAYS_Y[1] - DAYS_Y[0]):.2f}" class="hl"/>
<path class="days" id="days" d="{days_path(v)}"/>
<g id="overlay">{ov}</g>
<rect id="hit" x="0" y="0" width="{W}" height="{H}" fill="transparent"/>
</svg>"""

g = res["gates"]


def minus(s: str) -> str:
    return s.replace("-", "\u2212")


def pct(x, nd=1):
    return minus(f"{100 * x:.{nd}f}%")


def pp(ci):
    return minus(f"{ci[0]:.1f} to {ci[1]:.1f}")


grid_rows = "".join(
    f"<tr><td>{c['m']:.0%}</td><td>{c['s']:.1%}</td><td>{pct(c['base_rate'])}</td><td>{pct(c['cand_rate'])}</td>"
    f"<td>{minus(f"{c['delta_pp']:.1f}")}</td><td>{pp(c['delta_ci'])}</td></tr>" for c in res["grid"])
year_rows = "".join(
    f"<tr><td>{y['year']}</td><td>{y['quotes']}</td><td>{pct(y['base_rate'])}</td><td>{pct(y['cand_rate'])}</td>"
    f"<td>{y['cand_mean_days']:.1f}</td></tr>" for y in res["by_year"])
gate_rows = "".join(
    f"<tr><td>{name}</td><td>{need}</td><td>{got}</td><td class=\"{'' if ok else 'fail'}\">{'pass' if ok else 'fail'}</td></tr>"
    for name, need, got, ok in [
        ("1. Fair offer", "mean days ≥ 29.5", f"{res['offered_days']['mean']:.1f}", g["1_fair_offer_mean_days_ge_29.5"]),
        ("2. Practical margin", "relative cut ≥ 15%", pct(P["rel_reduction"]), g["2_rel_reduction_ge_15pct"]),
        ("3. Not chance", "lower 95% bound > 0", minus(f"{P['delta_ci'][0]:.1f} pts"), g["3_delta_ci_lower_gt_0"])])
verdict = res["verdict"]
mb = res["secondary_matched_baseline"]

payload = {"dates": [str(x) for x in d], "rates": r.tolist(), "L": L, "N": N, "m": M, "s": S, "first": int(idx[0]),
           "count": len(idx), "v30": v.tolist(), "today": today_days, "W": W, "x0": str(X0), "x1": str(X1),
           "rate": {"min": rmin, "max": rmax, "y": RATE_Y}, "lanes": [LANE_A, LANE_B], "daysY": DAYS_Y,
           "primary": {"base": P["base_rate"], "cand": P["cand_rate"]}}

page = f"""<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How long can a rupee quote stand?</title>
<meta name="description" content="A pre-registered test of quote validity rules for an importer pricing euro parts in rupees, on ECB EUR/INR rates 2019 to 2026. It failed.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+Condensed:wght@600&family=IBM+Plex+Sans:ital,wght@0,400;0,600;1,400&display=swap">
<link rel="stylesheet" href="style.css">
<script>document.documentElement.classList.add("js")</script>
</head>
<body>
<main>
<header class="mast"><span>Rupee quote validity · ECB EUR/INR</span><span>Pre-registered · run once · snapshot {snap["last"]}</span></header>

<h1>How long can a rupee quote stand?</h1>
<p class="lede">A Pune parts importer buys a part in euros and promises a garage a rupee price for {N} days. If the
rupee slips before the garage says yes, the margin goes. I tested a rule that gives shorter quotes when the rupee has
been jumpy and longer ones when it has been calm.</p>
<p class="lede">On {res["quote_dates"]:,} quote dates from 2019 to 2026 the rule breached <strong>{pct(P["cand_rate"])}</strong>
of quotes against <strong>{pct(P["base_rate"])}</strong> for a fixed {N} days: a {pct(P["rel_reduction"])} cut, short of the
15% I set in advance, and the 95% interval ({pp(P["delta_ci"])} points) includes zero.
<span class="verdict{' pass' if verdict == 'PASS' else ''}">Pre-registered test: {'passed' if verdict == 'PASS' else 'failed'}.</span></p>

<figure>
<div class="chart"><div class="scroll">{chart}</div></div>
<div class="legend"><span><i class="key"></i>quote stayed within the buffer</span><span><i class="key bad"></i>breached on some day it was open</span><span>buffer {M:.0%}, spread {S:.0%}</span></div>
<p class="readout" id="readout" aria-live="polite">{ex_text}</p>
<figcaption>Each tick is one quote date. A quote breaches if, on any ECB fixing day while it is open, the rupee cost of
the euro invoice plus the bank's spread exceeds the price. <span class="needs-js">Point at the chart to replay any quote.</span> <span class="phone">Scroll the chart sideways for later years.</span></figcaption>
</figure>

<section class="figures" aria-label="Headline figures">
<div><span class="big">{pct(P["base_rate"])}</span><span>fixed {N} days, quotes breached</span></div>
<div><span class="big">{pct(P["cand_rate"])}</span><span>volatility rule, quotes breached</span></div>
<div><span class="big">{P["delta_pp"]:.1f} pts</span><span>difference, 95% interval {pp(P["delta_ci"])}</span></div>
<div><span class="big red">{verdict}</span><span>needed a 15% cut and an interval above zero</span></div>
</section>

<h2 id="calc">Price your own quote</h2>
<p>Enter one part. The rule uses only ECB rates published before the quote; the latest is ₹{r[-1]:.3f} per euro on
{fmt_date(d[-1])}. Changing the inputs replays the chart above with your numbers. That replay is exploratory: the test
is the fixed result on this page.</p>
<div class="calc">
<fieldset class="needs-js">
<label><span>Euro cost of the part</span><input id="eur" inputmode="decimal" value="1000"></label>
<label><span>Your rupee price<small>or set the buffer below</small></span><input id="price" inputmode="decimal"></label>
<label><span>Buffer you can lose to FX<small>% above reference cost</small></span><input id="m" inputmode="decimal" value="3"></label>
<label><span>Bank spread over the ECB rate<small>%</small></span><input id="s" inputmode="decimal" value="1"></label>
<label><span>Your usual validity<small>days</small></span><input id="n" inputmode="numeric" value="30"></label>
</fieldset>
<div class="answer">
<div class="tag">Rule's validity for a quote on the next fixing day</div>
<div class="days"><output id="today">{today_days}</output> <small>days</small></div>
<p class="small" id="answer-text">Against your usual {N} days. {"The rupee has been jumpier than over the past two years, so the rule shortens the quote." if today_days < N else "The rupee has been calmer than over the past two years, so the rule lengthens the quote."} The quote breaches if the ECB rate passes <output id="be">₹{r[-1] * (1 + M) / (1 + S):.2f}</output>.</p>
<p class="small" id="replay-sum"></p>
<p class="small nojs">With JavaScript off this shows the pre-registered case: €1,000, 3% buffer, 1% spread, 30 days.</p>
</div>
</div>

<h2 id="test">The test, as registered</h2>
<p>The rule and its pass bar were committed before any test-period quote was scored. The volatility lookback
(L = {L} fixes) was chosen on 2011–2018 quotes only. The test ran once, on 2 Jan 2019 to 22 Sep 2026.</p>
<div class="scroll"><table><thead><tr><th>Gate</th><th>Needed</th><th>Got</th><th></th></tr></thead><tbody>{gate_rows}</tbody></table></div>
<p class="small">95% intervals: paired circular block bootstrap by quote date, blocks of 63 dates (a 90-day window spans
61 to 65 fixing days), 10,000 resamples. With 126-date blocks the interval is {pp(res["primary_block_126"]["delta_ci"])} points.
The {res["quote_dates"]:,} quote dates form only {P["base_episodes"]} and {P["cand_episodes"]} separate breach episodes,
which is why the interval is wide.</p>

<h3>Where it won and where it lost</h3>
<p>It won in four years (2021, 2022, 2025, 2026) and lost in four (2019, 2023, 2024, and 2020 by 0.4 points). The big
wins came when it cut quotes short (2022 and 2025, about 16 and 21 days on average). Long offers cut both ways: about
44 days in 2021 won, while 41 to 44 days in 2019 and 2024 lost when the rupee moved.</p>
<div class="scroll"><table><thead><tr><th>Year</th><th>Quotes</th><th>Fixed {N}</th><th>Rule</th><th>Rule's mean days</th></tr></thead><tbody>{year_rows}</tbody></table></div>

<h3>Other buffers and spreads (declared in advance, descriptive)</h3>
<p>The rule breaches less in all nine cells; only the 5% buffer with 0.5% spread has an interval above zero. The grid
cannot change the verdict.</p>
<div class="scroll"><table><thead><tr><th>Buffer</th><th>Spread</th><th>Fixed {N}</th><th>Rule</th><th>Diff, pts</th><th>95% interval</th></tr></thead><tbody>{grid_rows}</tbody></table></div>
<p class="small">Against a fixed {mb["days"]} days, the rule's own average, the cut is {pct(mb["rel_reduction"])} with an
interval of {pp(mb["delta_ci"])} points. Last-day acceptance: {pct(P["base_last_day_rate"])} vs {pct(P["cand_last_day_rate"])}.
Mean overrun on each policy's own breaching quotes: ₹{P["base_overrun_per_100"]:.2f} vs ₹{P["cand_overrun_per_100"]:.2f} per ₹100.</p>

<h2 id="method">How it works</h2>
<p><b>Breach.</b> A quote on date <i>t</i> is priced off <i>r</i><sub>0</sub>, the last ECB rate published before
<i>t</i>: price = euro cost × <i>r</i><sub>0</sub> × (1 + buffer). On each fixing day <i>d</i> from <i>t</i> to
<i>t</i> + days − 1 the importer could have to pay euro cost × <i>r<sub>d</sub></i> × (1 + spread). If that ever exceeds
the price, the quote breached. The euro amount cancels, so only (1 + buffer) / (1 + spread) matters.</p>
<p><b>Timing.</b> The ECB fixes the rate around 14:10 CET and publishes it around 16:00 CET, after Indian business
hours, so a quote can only use the previous day's rate. Acceptance and payment fall on ECB fixing days; Indian bank
holidays are ignored.</p>
<p><b>The rule.</b> For a random walk the chance of crossing a fixed line within <i>V</i> days depends on σ²<i>V</i>,
so equal risk per quote means <i>V</i> ∝ 1/σ². Days = c / σ², kept between 7 and 90, where σ is the standard deviation of
the last {L} daily changes and c is reset each day so the past 500 quote dates would have averaged {N} days.</p>
<p><b>Rate used.</b> The ECB reference rate stands in for the bank's rate. On {cross["same_day_total"]} June days in
2009–2026 it differed from India's reference rate (RBI archive) by a median of {cross["median_abs_pct"]:.2f}%; June
2019–2021 returned no rows.</p>

<h2 id="changes">What changed from the plan</h2>
<ol>
<li>The 22 Dec 2026 download was lost from a scratch folder; the series was re-downloaded on 25 Dec, cut at 21 Dec,
and checked against every figure recorded from the first copy.</li>
<li>No lookback matched the {N}-day average within half a day on 2011–2018 (they ran 2.3 to 2.9 days long), so the
match was made one-sided, at least 29.5 days, the same as test gate 1. Decided before any test result.</li>
<li>The one test run was set off by the test suite instead of by hand. It used the frozen code and data, was not
repeated, and nobody read it before this was logged.</li>
</ol>

<footer>
<p>Rates: European Central Bank euro foreign exchange reference rates, <a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html">ecb.europa.eu</a>,
snapshot to {fmt_date(d[-1])} (series SHA-256 <code>{snap["series_sha256"][:12]}…</code>). The ECB publishes these rates
for information only. Every figure here is derived from them by this project. Cross-check: Reserve Bank of India
reference-rate archive, <a href="https://www.rbi.org.in/scripts/ReferenceRateArchive.aspx">rbi.org.in</a>; only summary
differences are shown.</p>
<p>The importer is illustrative; no company's data is used. This is a portfolio analysis, not financial advice. Code,
pre-registration and deviations: <code>ANALYSIS_PLAN.md</code>, <code>DEVIATIONS.md</code>, <code>RESULTS.md</code>. By Medhansh Shekhawat.</p>
</footer>
</main>
<script id="data" type="application/json">{json.dumps(payload, separators=(",", ":"))}</script>
<script src="rq.js"></script>
<script src="app.js"></script>
</body>
</html>
"""
(ROOT / "site" / "index.html").write_text(page)
print("wrote site/index.html", len(page) // 1024, "KB; example quote", d[ex_i], "today", today_days)
