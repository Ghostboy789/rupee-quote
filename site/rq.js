// Same rule and breach definition as rupeequote/rule.py and breach.py; tests/test_parity.py holds them equal.
(function (root) {
  const VMIN = 7, VMAX = 90, HISTORY = 500, DAY = 86400000;
  const clip = (x) => Math.min(VMAX, Math.max(VMIN, x));

  function sigma(lr, i, L) { // lr[k] = ln(r_k / r_(k-1)), k >= 1; uses k = i-L .. i-1
    if (i - L < 1) throw new Error("not enough history");
    let m = 0;
    for (let k = i - L; k < i; k++) m += lr[k];
    m /= L;
    let ss = 0;
    for (let k = i - L; k < i; k++) ss += (lr[k] - m) ** 2;
    return Math.sqrt(ss / (L - 1));
  }

  function solveC(w, n) {
    let lo = Math.log(VMIN / Math.max(...w)), hi = Math.log(VMAX / Math.min(...w));
    for (let it = 0; it < 200; it++) {
      const mid = (lo + hi) / 2, c = Math.exp(mid);
      let s = 0;
      for (const x of w) s += clip(c * x);
      if (s / w.length < n) lo = mid; else hi = mid;
    }
    return Math.exp((lo + hi) / 2);
  }

  function logReturns(rates) {
    const lr = new Float64Array(rates.length);
    for (let k = 1; k < rates.length; k++) lr[k] = Math.log(rates[k] / rates[k - 1]);
    return lr;
  }

  // Candidate days for quote indices idx (ascending). Index rates.length means "the next fixing day".
  function offeredDays(rates, idx, L, n) {
    const lr = logReturns(rates), sig = new Map();
    const s = (j) => { if (!sig.has(j)) sig.set(j, sigma(lr, j, L)); return sig.get(j); };
    return idx.map((i) => {
      const w = [];
      for (let j = i - HISTORY; j < i; j++) w.push(1 / s(j) ** 2);
      return Math.floor(clip(solveC(w, n) / s(i) ** 2) + 0.5);
    });
  }

  // dates: ms since epoch (UTC midnight). Returns per quote: breach, worst ratio day, overrun per Rs 100.
  function outcomes(dates, rates, idx, days, m, s) {
    return idx.map((i, k) => {
      const v = Array.isArray(days) ? days[k] : days, r0 = rates[i - 1], price = r0 * (1 + m);
      const end = dates[i] + (v - 1) * DAY;
      if (end > dates[dates.length - 1]) throw new Error("window past data");
      let worst = -Infinity, worstAt = i, j = i;
      for (; j < dates.length && dates[j] <= end; j++) {
        const c = rates[j] * (1 + s);
        if (c > worst) { worst = c; worstAt = j; }
      }
      return { breach: worst > price, last: rates[j - 1] * (1 + s) > price, worstAt, end: j,
               overrun: (100 * (worst - price)) / r0 };
    });
  }

  const api = { VMIN, VMAX, HISTORY, sigma, solveC, offeredDays, outcomes };
  if (typeof module !== "undefined") module.exports = api; else root.RQ = api;
})(this);
