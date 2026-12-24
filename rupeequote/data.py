"""ECB euro reference rates for INR: fetch the frozen snapshot, check it, load it."""
import csv
import hashlib
import io
import json
import pathlib
import subprocess
import tempfile
import zipfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SERIES = ROOT / "data" / "inr_eur_ecb.csv"
SNAPSHOT = ROOT / "data" / "snapshot.json"
ZIP_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
API_URL = "https://data-api.ecb.europa.eu/service/data/EXR/D.INR.EUR.SP00.A?format=csvdata"

# The pre-registered snapshot: full CSV as downloaded on 22 Dec 2026 (last-modified 21 Dec 2026).
SNAPSHOT_CSV_SHA256 = "67eb55c817abd7909637e3e6898f1d394547fa5c8f0525540302f9ede260af76"
FIRST, LAST = "2009-01-02", "2026-12-21"

# Periods from ANALYSIS_PLAN.md (quote dates are ECB fixing days inside these bounds).
CAL = (np.datetime64("2011-07-01"), np.datetime64("2018-09-28"))
CAL_CUTOFF = np.datetime64("2018-12-31")  # calibration code never sees a later rate
TEST = (np.datetime64("2019-01-02"), np.datetime64("2026-09-22"))


def http_get(url: str, form: list[tuple[str, str]] | None = None, jar: str | None = None) -> tuple[bytes, str]:
    """Body and response headers via curl (the system curl trusts this Mac's keychain; uv Pythons do not)."""
    with tempfile.NamedTemporaryFile() as h:
        cmd = ["curl", "-sS", "-L", "--fail", "--max-time", "90", "-A", "Mozilla/5.0", "-D", h.name, url]
        if jar:
            cmd += ["-c", jar, "-b", jar]
        for k, v in form or []:
            cmd += ["--data-urlencode", f"{k}={v}"]
        body = subprocess.run(cmd, check=True, capture_output=True).stdout
        return body, pathlib.Path(h.name).read_text(errors="replace")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def parse_ecb_csv(text: str) -> list[tuple[str, str]]:
    """INR column of eurofxref-hist.csv as (date, rate) strings, oldest first, N/A and blanks dropped."""
    rows = [(r["Date"], r["INR"].strip()) for r in csv.DictReader(io.StringIO(text))]
    return sorted((d, v) for d, v in rows if v and v != "N/A")


def series_text(rows) -> str:
    return "date,inr_per_eur\n" + "".join(f"{d},{v}\n" for d, v in rows)


def fetch() -> dict:
    """Download the zip, keep INR rows up to LAST, write data/ files. Refuses a series that differs from the pin."""
    raw, headers = http_get(ZIP_URL)
    last_modified = next((x.split(":", 1)[1].strip() for x in headers.splitlines()
                          if x.lower().startswith("last-modified:")), None)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        csv_bytes = z.read("eurofxref-hist.csv")
    rows = [x for x in parse_ecb_csv(csv_bytes.decode()) if x[0] <= LAST]
    text = series_text(rows)
    snap = {
        "source": ZIP_URL,
        "last_modified": last_modified,
        "full_csv_sha256": sha256(csv_bytes),
        "full_csv_matches_preregistered_snapshot": sha256(csv_bytes) == SNAPSHOT_CSV_SHA256,
        "series_sha256": sha256(text.encode()),
        "rows": len(rows),
        "first": rows[0][0],
        "last": rows[-1][0],
    }
    if SNAPSHOT.exists() and json.loads(SNAPSHOT.read_text())["series_sha256"] != snap["series_sha256"]:
        raise SystemExit("downloaded INR series differs from the frozen one; not overwriting")
    SERIES.write_text(text)
    SNAPSHOT.write_text(json.dumps(snap, indent=2) + "\n")
    return snap


def api_check(rows) -> dict:
    """Compare the series with the ECB data API, from 2009 on."""
    api = list(csv.DictReader(io.StringIO(http_get(API_URL)[0].decode())))
    have = dict(rows)
    vals = {a["TIME_PERIOD"]: a["OBS_VALUE"] for a in api if FIRST <= a["TIME_PERIOD"] <= LAST}
    with_value = {d: v for d, v in vals.items() if v}
    pre = [a for a in api if a["TIME_PERIOD"] < FIRST and a["OBS_VALUE"]]
    return {
        "api_rows_total": len(api),
        "api_first": min(a["TIME_PERIOD"] for a in api),
        "api_values_from_2009": len(with_value),
        "api_blank_rows_from_2009": len(vals) - len(with_value),
        "equal_to_zip": sum(float(v) == float(have.get(d, "nan")) for d, v in with_value.items()),
        "zip_rows": len(have),
        "pre_2009_values_flagged_indicative": sum(a["OBS_COM"] == "Indicative rate" for a in pre),
        "pre_2009_values": len(pre),
    }


def load() -> tuple[np.ndarray, np.ndarray]:
    """Dates (datetime64[D]) and rates, after checking the frozen hash."""
    text = SERIES.read_text()
    want = json.loads(SNAPSHOT.read_text())["series_sha256"]
    if sha256(text.encode()) != want:
        raise SystemExit(f"{SERIES} does not match snapshot.json")
    rows = [line.split(",") for line in text.splitlines()[1:]]
    return np.array([d for d, _ in rows], dtype="datetime64[D]"), np.array([float(v) for _, v in rows])
