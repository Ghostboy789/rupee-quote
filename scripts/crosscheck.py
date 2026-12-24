"""June of each year 2009-2026: RBI vs ECB. Rows stay internal (FBIL reuse terms unchecked); summary is public."""
import json
import statistics as st

from rupeequote import crosscheck, data

d, r = data.load()
ecb = {str(x): float(v) for x, v in zip(d, r)}
rows, months = [], []
for y in range(2009, 2027):
    got = crosscheck.fetch(f"01/06/{y}", f"30/06/{y}")
    diffs = [abs(ecb[k] / v - 1) for k, v in sorted(got.items()) if k in ecb]
    rows += [(k, v, ecb.get(k)) for k, v in sorted(got.items())]
    months.append({"year": y, "rbi_rows": len(got), "same_day": len(diffs),
                   "median_abs_pct": round(100 * st.median(diffs), 3) if diffs else None,
                   "max_abs_pct": round(100 * max(diffs), 3) if diffs else None})
alld = [abs(e / v - 1) for _, v, e in rows if e]
summary = {"source": crosscheck.URL, "months": months, "same_day_total": len(alld),
           "median_abs_pct": round(100 * st.median(alld), 3), "share_over_1pct": round(sum(x > 0.01 for x in alld) / len(alld), 3),
           "empty_months": [m["year"] for m in months if not m["rbi_rows"]],
           "expectation": "median abs difference <= 0.5%",
           "met": st.median(alld) <= 0.005}
internal = data.ROOT.parent / "rupee-quote-internal" / "rbi_june_sample.csv"
internal.write_text("date,rbi_inr_per_eur,ecb_inr_per_eur\n" + "".join(f"{a},{b},{c}\n" for a, b, c in rows))
(data.ROOT / "results" / "crosscheck.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=1))
