// Calculator and replay on top of the static page. Without JS the page shows the pre-registered case.
(function () {
  const D = JSON.parse(document.getElementById("data").textContent);
  const ms = D.dates.map((s) => Date.parse(s + "T00:00:00Z"));
  const DAY = 86400000, x0 = Date.parse(D.x0 + "T00:00:00Z"), x1 = Date.parse(D.x1 + "T00:00:00Z");
  const idx = Array.from({ length: D.count }, (_, k) => D.first + k);
  const X = (t) => +((D.W * (t - x0)) / (x1 - x0)).toFixed(2);
  const Y = (rate) => +(D.rate.y[1] - ((rate - D.rate.min) / (D.rate.max - D.rate.min)) * (D.rate.y[1] - D.rate.y[0])).toFixed(2);
  const $ = (id) => document.getElementById(id);
  const svg = $("replay"), NS = "http://www.w3.org/2000/svg";
  const inr = (x) => "₹" + x.toLocaleString("en-IN", { maximumFractionDigits: 0 });
  const MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
  const fdate = (t) => { const d = new Date(t); return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`; };
  const num = (el) => parseFloat(String(el.value).replace(/[, ₹€%]/g, ""));
  const r0now = D.rates[D.rates.length - 1];
  const cache = new Map([[D.N, D.v30]]);
  let st = { m: D.m, s: D.s, n: D.N, v: D.v30, base: null, cand: null };

  function daysFor(n) {
    if (!cache.has(n)) cache.set(n, RQ.offeredDays(D.rates, idx, D.L, n));
    return cache.get(n);
  }

  function ticks(res, y, bad) {
    let p = "";
    res.forEach((q, k) => { if (q.breach === bad) p += `M${X(ms[idx[k]])} ${y}v26`; });
    return p;
  }

  function draw() {
    st.base = RQ.outcomes(ms, D.rates, idx, st.n, st.m, st.s);
    st.cand = RQ.outcomes(ms, D.rates, idx, st.v, st.m, st.s);
    const [A, B] = D.lanes;
    $("ta-ok").setAttribute("d", ticks(st.base, A, false));
    $("ta-bad").setAttribute("d", ticks(st.base, A, true));
    $("tb-ok").setAttribute("d", ticks(st.cand, B, false));
    $("tb-bad").setAttribute("d", ticks(st.cand, B, true));
    const dy = (k) => +(D.daysY[1] - ((k - 7) / 83) * (D.daysY[1] - D.daysY[0])).toFixed(2);
    $("days").setAttribute("d", "M" + st.v.map((k, j) => `${X(ms[idx[j]])},${dy(k)}`).join(" L"));
    const rate = (a) => ((100 * a.filter((q) => q.breach).length) / a.length).toFixed(1) + "%";
    const pre = st.n === D.N && st.m === D.m && st.s === D.s;
    const lanes = svg.querySelectorAll(".lane-label");
    lanes[0].textContent = `Fixed ${st.n} days · ${rate(st.base)} breached`;
    lanes[1].textContent = `Volatility rule · ${rate(st.cand)} breached`;
    const mean = st.v.reduce((a, b) => a + b, 0) / st.v.length;
    lanes[2].textContent = `Days the rule offered (7 to 90; mean ${mean.toFixed(1)})`;
    document.querySelector(".legend span:last-child").textContent = pre
      ? `buffer ${fmtPct(D.m)}, spread ${fmtPct(D.s)} · the pre-registered case`
      : `your numbers: buffer ${fmtPct(st.m)}, spread ${fmtPct(st.s)}, ${st.n} days · exploratory, not the test`;
    $("replay-sum").textContent = pre ? "" :
      `Replayed on 2019–2026 quote dates: fixed ${st.n} days breached ${rate(st.base)}, the rule ${rate(st.cand)} ` +
      `(mean ${mean.toFixed(1)} days). Exploratory: the registered test is below.`;
  }

  const fmtPct = (x) => +(100 * x).toFixed(2) + "%";

  let lastK = D.count - 1;
  function overlay(k) {
    lastK = k;
    const i = idx[k], t = ms[i], r0 = D.rates[i - 1], thr = (r0 * (1 + st.m)) / (1 + st.s);
    const g = $("overlay");
    g.textContent = "";
    const add = (tag, a) => { const e = document.createElementNS(NS, tag); for (const n in a) e.setAttribute(n, a[n]); g.appendChild(e); return e; };
    const fx = st.base[k], ru = st.cand[k], vr = st.v[k];
    add("rect", { x: X(t), y: D.rate.y[0], width: X(t + Math.max(st.n, vr) * DAY) - X(t), height: D.rate.y[1] - D.rate.y[0], class: "band" });
    [[st.n, 176, fx], [vr, 186, ru]].forEach(([v, y, q]) =>
      add("rect", { x: X(t), y, width: Math.max(1.5, X(t + v * DAY) - X(t)), height: 6, class: q.breach ? "win" : "win-ok" }));
    add("line", { x1: X(t), x2: X(t + Math.max(st.n, vr) * DAY), y1: Y(thr), y2: Y(thr), class: "thr" });
    add("line", { x1: X(t), x2: X(t), y1: D.rate.y[0], y2: D.lanes[1] + 26, class: "cursor" });
    [fx, ru].forEach((q) => { if (q.breach) add("circle", { cx: X(ms[q.worstAt]), cy: Y(D.rates[q.worstAt]), r: 3, class: "dot" }); });
    const say = (label, v, q) => `${label}, ${v} days: ` + (q.breach
      ? `<b class="bad">breached</b>, worst ₹${D.rates[q.worstAt].toFixed(2)} on ${fdate(ms[q.worstAt])}, overrun ₹${q.overrun.toFixed(2)} per ₹100`
      : "safe");
    $("readout").innerHTML = `Quote of <b>${fdate(t)}</b> at ₹${r0.toFixed(2)} per euro, breach above ₹${thr.toFixed(2)}. ` +
      say("Fixed", st.n, fx) + ". " + say("Rule", vr, ru) + ".";
  }

  function pointer(ev) {
    const p = svg.createSVGPoint();
    p.x = ev.clientX; p.y = ev.clientY;
    const x = p.matrixTransform(svg.getScreenCTM().inverse()).x;
    const t = x0 + (x / D.W) * (x1 - x0);
    let k, lo = 0, hi = idx.length - 1;
    while (lo <= hi) { const mid = (lo + hi) >> 1; if (ms[idx[mid]] < t) lo = mid + 1; else hi = mid - 1; }
    k = Math.min(idx.length - 1, Math.max(0, lo));
    if (k > 0 && t - ms[idx[k - 1]] < ms[idx[k]] - t) k--;
    overlay(k);
  }

  // calculator
  const el = { eur: $("eur"), price: $("price"), m: $("m"), s: $("s"), n: $("n") };
  const setPrice = () => { el.price.value = Math.round(num(el.eur) * r0now * (1 + num(el.m) / 100)).toLocaleString("en-IN"); };
  let timer;
  function update(from) {
    if (from === "price") {
      const b = (num(el.price) / (num(el.eur) * r0now) - 1) * 100;
      if (isFinite(b)) el.m.value = +b.toFixed(2);
    } else if (from !== "s" && from !== "n") setPrice();
    const m = num(el.m) / 100, s = num(el.s) / 100, n = Math.round(num(el.n));
    const ok = [m, s].every((x) => isFinite(x) && x > -0.5 && x < 0.5) && n >= 7 && n <= 90;
    Object.values(el).forEach((e) => e.setAttribute("aria-invalid", String(!ok && e !== el.eur && e !== el.price)));
    if (!ok) { $("answer-text").textContent = "Buffer and spread must be between −50% and 50%; validity between 7 and 90 days."; return; }
    clearTimeout(timer);
    timer = setTimeout(() => {
      const today = RQ.offeredDays(D.rates, [D.rates.length], D.L, n)[0];
      $("today").textContent = today;
      const be = (r0now * (1 + m)) / (1 + s);
      $("be").textContent = "₹" + be.toFixed(2);
      $("answer-text").innerHTML =
        `Against your usual ${n} days. ${today < n ? "The rupee has been jumpier than over the past two years, so the rule shortens the quote."
          : today > n ? "The rupee has been calmer than over the past two years, so the rule lengthens the quote." : "Recent volatility is about average."} ` +
        `Reference cost ${inr(num(el.eur) * r0now)}; the quote breaches if the ECB rate passes <output id="be">₹${be.toFixed(2)}</output>` +
        (s >= m ? ", which it already does: the spread eats the whole buffer." : ".");
      st = { ...st, m, s, n, v: daysFor(n) };
      draw();
      overlay(lastK);
    }, 120);
  }
  Object.entries(el).forEach(([k, e]) => e.addEventListener("input", () => update(k)));
  svg.addEventListener("pointermove", (e) => { pointer(e); });
  svg.addEventListener("pointerdown", (e) => { pointer(e); });
  setPrice();
  st.base = RQ.outcomes(ms, D.rates, idx, st.n, st.m, st.s);
  st.cand = RQ.outcomes(ms, D.rates, idx, st.v, st.m, st.s);
  const exampleQuote = $("readout").textContent.match(/quote of (\d+ \w+ \d{4})/i);
  overlay(exampleQuote ? Math.max(0, idx.findIndex((i) => fdate(ms[i]) === exampleQuote[1])) : lastK);

  // the one motion: tick lanes sweep in once, in date order
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const cp = document.createElementNS(NS, "clipPath"), rect = document.createElementNS(NS, "rect");
    cp.id = "sweep"; rect.setAttribute("height", 400); rect.setAttribute("width", 0); cp.appendChild(rect); svg.appendChild(cp);
    const lanes = ["ta-ok", "ta-bad", "tb-ok", "tb-bad", "days"].map($);
    lanes.forEach((e) => e.setAttribute("clip-path", "url(#sweep)"));
    const t0 = performance.now(), dur = 600;
    (function step(now) {
      const p = Math.min(1, Math.max(0, (now - t0) / dur)), e = 1 - (1 - p) ** 3;
      rect.setAttribute("width", D.W * e);
      if (p < 1) requestAnimationFrame(step); else lanes.forEach((x) => x.removeAttribute("clip-path"));
    })(t0);
  }
})();
