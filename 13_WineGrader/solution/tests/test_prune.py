import numpy as np

from ml.prune import compare, curve


def test_compare_counts_and_agrees():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(800, 3))
    r = compare(X, rng.normal(size=(50, 3)), np.ones(3), 2, 5, 16)
    assert r["same"] == r["queries"] == 50
    assert r["linear_calcs"] == 800 and r["tree_calcs"] < 800


def test_fewer_features_less_work():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(2000, 8))
    rows = curve(X, X[:60], list(range(8)), 2, 5, 16, sizes=(2, 8))
    assert rows[0]["features"] == 2 and rows[0]["share"] < rows[1]["share"]
