import numpy as np
import pytest

from rupeequote import calibrate, data


def test_guard_rejects_later_rates():
    d, r = data.load()
    with pytest.raises(ValueError):
        calibrate.calibrate(d, r)
    with pytest.raises(ValueError):
        calibrate.calibrate(d[d <= np.datetime64("2019-01-02")], r[d <= np.datetime64("2019-01-02")])
