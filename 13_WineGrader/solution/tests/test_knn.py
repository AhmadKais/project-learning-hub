import numpy as np
import pytest
from sklearn.neighbors import KNeighborsClassifier

from ml.baselines import CentroidClassifier, MajorityClassifier
from ml.folds import stratified_holdout, stratified_kfold
from ml.knn import KNNClassifier, vote
from ml.scores import confusion, macro_f1, per_class, summary


def test_vote_by_hand():
    prior = np.array([0.4, 0.4, 0.2])
    assert vote([1.0, 1.0, 2.0], [1, 1, 2], prior, 0) == (1, pytest.approx(0.8))
    grade, _ = vote([1.0, 1.0, 1.0], [1, 1, 2], prior, 1)      # 1/0.4 + 1/0.4 = 5 against 1/0.2 = 5: a tie
    assert grade == 1                                           # the nearest wine wins the tie
    assert vote([1.0, 1.0, 0.9], [1, 1, 2], prior, 1)[0] == 2   # alpha lifts the rare grade


def test_explain(wines):
    X, y = wines
    model = KNNClassifier(k=5, p=1, alpha=0).fit(X[:250], y[:250])
    pred = model.explain(X[250])
    assert len(pred.neighbours) == 5 and 0 < pred.confidence <= 1
    dists = [d for _, _, d in pred.neighbours]
    assert dists == sorted(dists)
    assert model.explain(X[250]) == pred                    # the same wine, the same answer


def test_weight_zero_removes_a_feature(wines):
    X, y = wines
    w = np.ones(12)
    w[3] = 0
    a = KNNClassifier(5, 2, 0, w).fit(X, y).predict(X[:40])
    X2 = X.copy()
    X2[:, 3] = 1000 * np.random.default_rng(0).normal(size=len(X))
    assert np.array_equal(a, KNNClassifier(5, 2, 0, w).fit(X2, y).predict(X2[:40]))


@pytest.mark.parametrize("p", [1, 2])
def test_same_as_sklearn(wines, p):
    X, y = wines
    ours = KNNClassifier(7, p, 0).fit(X[:200], y[:200]).predict(X[200:])
    theirs = KNeighborsClassifier(7, weights="distance", p=p, algorithm="brute").fit(X[:200], y[:200])
    assert np.array_equal(ours, theirs.predict(X[200:]))


def test_by_hand():
    y = np.array([0, 0, 1, 1, 2, 2])
    p = np.array([0, 1, 1, 1, 2, 0])
    assert confusion(y, p).tolist() == [[1, 1, 0], [0, 2, 0], [1, 0, 1]]
    precision, recall, f1 = per_class(confusion(y, p))
    assert precision.tolist() == [0.5, 2 / 3, 1.0] and recall.tolist() == [0.5, 1.0, 0.5]
    assert macro_f1(y, p) == pytest.approx(np.mean([0.5, 0.8, 2 / 3]))


def test_always_medium():
    y = np.array([0] * 37 + [1] * 44 + [2] * 19)
    s = summary(y, np.ones(100, dtype=int))
    assert s["accuracy"] == 0.44 and s["recall_high"] == 0
    assert s["macro_f1"] == pytest.approx(2 * 0.44 / 1.44 / 3)      # about 0.20, like the real data


def test_folds_are_stratified_and_disjoint():
    y = np.array([0] * 400 + [1] * 450 + [2] * 150)
    folds = stratified_kfold(y, 5, 0)
    tests = np.concatenate([te for _, te in folds])
    assert sorted(tests.tolist()) == list(range(len(y)))
    for tr, te in folds:
        assert not set(tr) & set(te)
        assert abs((y[te] == 2).mean() - 0.15) < 0.01


def test_holdout():
    y = np.array([0] * 50 + [1] * 30 + [2] * 20)
    tr, va = stratified_holdout(y, 0.2, 0)
    assert len(va) == 20 and np.bincount(y[va]).tolist() == [10, 6, 4] and not set(tr) & set(va)


def test_baselines():
    X = np.array([[0.0, 0], [0, 1], [10, 10], [10, 11], [20, 0]])
    y = np.array([0, 0, 1, 1, 1])
    assert MajorityClassifier().fit(X, y).predict(X[:2]).tolist() == [1, 1]
    model = CentroidClassifier().fit(X, np.array([0, 0, 1, 1, 2]))
    assert model.predict(np.array([[1.0, 1], [19, 1]])).tolist() == [0, 2]
