"""Fetch the ECB INR series, pin it, and compare it with the ECB data API."""
import json

from rupeequote import data

snap = data.fetch()
rows = [tuple(line.split(",")) for line in data.SERIES.read_text().splitlines()[1:]]
check = data.api_check(rows)
(data.ROOT / "data" / "api_check.json").write_text(json.dumps(check, indent=2) + "\n")
print(json.dumps(snap | check, indent=2))
assert snap["rows"] == 4602 and (snap["first"], snap["last"]) == (data.FIRST, data.LAST), snap
assert check["equal_to_zip"] == check["api_values_from_2009"] == check["zip_rows"], check
