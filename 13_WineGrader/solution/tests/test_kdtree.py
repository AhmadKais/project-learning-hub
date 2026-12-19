import numpy as np
import pytest

from ml.index import LinearIndex
from ml.kdtree import KDTreeIndex


@pytest.mark.parametrize("p", [1, 2])
def test_tree_same_neighbours_as_linear(p):
    rng = np.random.default_rng(p)
    X, w = rng.normal(size=(1500, 5)), np.array([1, 2, 0.5, 0, 1.5])
    lin, tree = LinearIndex().build(X, w, p), KDTreeIndex(8).build(X, w, p)
    assert all(lin.query(q, 9) == tree.query(q, 9) for q in rng.normal(size=(1000, 5)))


def test_ties_ordered_by_row():
    X = np.array([[0.0, 0], [1, 0], [1, 0], [0, 1]])
    for index in (LinearIndex(), KDTreeIndex(1)):
        assert [r for _, r in index.build(X, np.ones(2), 2).query([0.0, 0], 4)] == [0, 1, 2, 3]


def test_tree_prunes_in_two_dimensions():
    X = np.random.default_rng(0).uniform(size=(5000, 2))
    tree = KDTreeIndex(16).build(X, np.ones(2), 2)
    for q in X[:200]:
        tree.query(q, 5)
    assert tree.mean_calcs() < 0.05 * len(X)
