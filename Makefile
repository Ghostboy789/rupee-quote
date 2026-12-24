PY = PYTHONPATH=. .venv/bin/python

.PHONY: env data crosscheck calibrate test-run site check

env:
	uv venv -p 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt

data:
	$(PY) scripts/fetch_data.py

crosscheck:
	$(PY) scripts/crosscheck.py

calibrate:
	$(PY) scripts/run_calibration.py

test-run:
	$(PY) scripts/run_test.py

site:
	$(PY) scripts/build_site.py

check:
	.venv/bin/ruff check . && $(PY) -m pytest -q
