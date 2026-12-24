"""The site's JavaScript must give the same days and breaches as the Python code (calibration dates only)."""
import json
import shutil
import subprocess

import numpy as np
import pytest

from rupeequote import breach, data, rule

NODE = """
const RQ = require(process.argv[1]); const x = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = x.cases.map(([n, m, s]) => { const v = RQ.offeredDays(x.rates, x.idx, x.L, n);
  const o = RQ.outcomes(x.dates, x.rates, x.idx, v, m, s);
  return { v, b: o.map(q => q.breach), l: o.map(q => q.last), o: o.map(q => q.overrun) }; });
process.stdout.write(JSON.stringify(out));
"""
CASES = [(30, 0.03, 0.01), (14, 0.02, 0.005), (60, 0.05, 0.015)]


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_js_matches_python():
    d, r = data.load()
    keep = d <= data.CAL_CUTOFF
    d, r = d[keep], r[keep]
    idx = breach.quote_indices(d, *data.CAL)[::6]
    payload = {"dates": (d.astype("datetime64[ms]").astype("int64")).tolist(), "rates": r.tolist(),
               "idx": idx.tolist(), "L": 20, "cases": CASES}
    res = json.loads(subprocess.run(["node", "-e", NODE, str(data.ROOT / "site" / "rq.js")],
                                    input=json.dumps(payload), capture_output=True, text=True, check=True).stdout)
    for (n, m, s), js in zip(CASES, res):
        v = rule.offered_days(r, idx, 20, n)
        b, last, over = breach.quote_outcomes(d, r, idx, v, m, s)
        assert js["v"] == v.tolist()
        assert js["b"] == b.tolist() and js["l"] == last.tolist()
        assert np.allclose(js["o"], over, rtol=0, atol=1e-9)
