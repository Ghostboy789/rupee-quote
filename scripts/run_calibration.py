"""Calibration: pick L on 2011-07-01..2018-09-28 with rates cut at 2018-12-31, write results/frozen_params.json."""
import json

from rupeequote import calibrate, data, rule

d, r = data.load()
keep = d <= data.CAL_CUTOFF
out = calibrate.calibrate(d[keep], r[keep])
out |= {"N": calibrate.N, "m": calibrate.M, "s": calibrate.S, "vmin": rule.VMIN, "vmax": rule.VMAX,
        "history": rule.HISTORY, "series_sha256": json.loads(data.SNAPSHOT.read_text())["series_sha256"],
        "code_sha256": calibrate.code_hash(), "code_files": list(calibrate.FROZEN_FILES)}
print(json.dumps(out, indent=2))
if out["chosen_L"] is None:
    raise SystemExit("no lookback offered at least 29.5 days on calibration; see ANALYSIS_PLAN.md risks")
(data.ROOT / "results" / "frozen_params.json").write_text(json.dumps(out, indent=2) + "\n")
