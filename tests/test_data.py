import numpy as np

from rupeequote import data

FIXTURE = """Date,USD,INR,JPY,
2009-01-06,1.3,65.1,N/A,
2009-01-02,1.3,67.125,N/A,
2009-01-05,1.3, ,N/A,
2009-01-07,1.3,N/A,N/A,
"""


def test_parse_drops_missing_and_sorts():
    assert data.parse_ecb_csv(FIXTURE) == [("2009-01-02", "67.125"), ("2009-01-06", "65.1")]


def test_frozen_series():
    d, r = data.load()
    assert len(d) == 4602 and str(d[0]) == data.FIRST and str(d[-1]) == data.LAST
    assert (np.diff(d).astype(int) > 0).all()
    assert not ((d.astype("datetime64[D]").view("int64") - 4) % 7 >= 5).any()  # 1970-01-01 was a Thursday
    assert r[0] == 67.125 and r[-1] == 98.906
