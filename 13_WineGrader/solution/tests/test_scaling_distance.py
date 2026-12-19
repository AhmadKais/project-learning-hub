import numpy as np
import pytest

from ml.index import LinearIndex
from ml.metrics import powered, powered_matrix, weighted_minkowski
from ml.scaler import MinMaxScaler, StandardScaler, from_dict, make_scaler


def test_zscore():
    X = np.array([[1.0, 10, 5], [3.0, 30, 5]])
    Z = StandardScaler().fit(X).transform(X)
    assert np.allclose(Z.mean(axis=0), 0) and np.allclose(Z[:, :2].std(axis=0), 1)
    assert np.all(Z[:, 2] == 0)                         # a constant column: no division by 0


def test_minmax():
    X = np.array([[0.0, 10], [5, 20], [10, 30]])
    assert np.allclose(MinMaxScaler().fit(X).transform(X), [[0, 0], [0.5, 0.5], [1, 1]])


def test_fit_on_train_only():
    train, test = np.array([[0.0], [2.0]]), np.array([[100.0]])
    s = StandardScaler().fit(train)
    before = (s.a.copy(), s.b.copy())
    s.transform(test)
    assert s.a == before[0] and s.b == before[1] and s.transform(test)[0, 0] == pytest.approx(99)


def test_save_and_load():
    X = np.random.default_rng(0).normal(size=(20, 3))
    s = make_scaler("minmax").fit(X)
    t = from_dict(s.to_dict())
    assert t.name == "minmax" and np.allclose(t.transform(X), s.transform(X))
    assert np.allclose(t.inverse(t.transform(X)), X)


def test_distance_by_hand():
    a, b, w = np.array([1.0, 2, 3]), np.array([4.0, 6, 3]), np.ones(3)
    assert weighted_minkowski(a, b, w, 1) == 7
    assert weighted_minkowski(a, b, w, 2) == 5
    assert weighted_minkowski(a, b, np.array([0, 1, 1]), 1) == 4    # weight 0: ignored


def test_powered_is_distance_to_the_p():
    rng = np.random.default_rng(1)
    a, B, w = rng.normal(size=4), rng.normal(size=(6, 4)), rng.uniform(0, 2, 4)
    d = powered(a, B, w, 2)
    assert np.allclose(d ** 0.5, [weighted_minkowski(a, b, w, 2) for b in B])
    assert np.allclose(powered_matrix(B, B, w, 1)[2], powered(B[2], B, w, 1))


def test_linear_index_nearest_first():
    X = np.array([[0.0, 0], [3, 0], [1, 0], [1, 0], [0, 2]])
    index = LinearIndex().build(X, np.ones(2), 1)
    assert index.query([0.0, 0], 4) == [(0.0, 0), (1.0, 2), (1.0, 3), (2.0, 4)]    # ties: by row
    assert index.calcs == 5 and index.mean_calcs() == 5
