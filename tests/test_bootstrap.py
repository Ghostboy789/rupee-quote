import numpy as np

from rupeequote import bootstrap


def test_blocks_kept_whole():
    idx = bootstrap.draws(50, 7, 20, np.random.default_rng(0))
    assert idx.shape == (20, 50)
    for row in idx:
        for j in range(0, 49, 7):
            seg = row[j:j + 7]
            assert ((np.diff(seg) % 50) == 1).all()


def test_seed_reproducible():
    g = np.random.default_rng(1)
    b, c = g.random(300) < 0.4, g.random(300) < 0.3
    assert bootstrap.delta_ci(b, c, 10, 500) == bootstrap.delta_ci(b, c, 10, 500)


def test_coverage_on_independent_data():
    g = np.random.default_rng(2)
    hits = 0
    for _ in range(200):
        b, c = g.random(400) < 0.40, g.random(400) < 0.35
        lo, hi = bootstrap.delta_ci(b, c, 5, 400, seed=int(g.integers(1 << 30)))["delta_ci"]
        hits += lo <= 5.0 <= hi
    assert 0.90 <= hits / 200 <= 0.99, hits
