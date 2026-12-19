import numpy as np

from ml.fold_distances import FoldDistances
from ml.knn import KNNClassifier
from ml.metrics import powered_matrix


def test_incremental_equals_from_scratch(wines):
    X, y = wines
    f = FoldDistances(X[:200], y[:200], X[200:], y[200:], np.ones(12), 1)
    for i, new in [(3, 0.0), (10, 2.0), (3, 1.5)]:
        f.commit(i, new, f.changed(i, new))
    assert np.allclose(f.D, powered_matrix(X[200:], X[:200], f.w, 1))
    assert f.w[3] == 1.5 and f.w[10] == 2.0


def test_same_answers_as_the_classifier(wines):
    X, y = wines
    w = np.random.default_rng(2).uniform(0, 2, 12)
    f = FoldDistances(X[:220], y[:220], X[220:], y[220:], w, 2)
    for k, alpha in [(1, 0), (5, 0.5), (9, 1)]:
        model = KNNClassifier(k, 2, alpha, w).fit(X[:220], y[:220])
        assert np.array_equal(f.predict(k, alpha), model.predict(X[220:]))
