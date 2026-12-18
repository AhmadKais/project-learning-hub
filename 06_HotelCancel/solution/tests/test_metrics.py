import numpy as np

from ml.evaluator import auc, confusion, metrics


def test_auc_perfect_and_random():
    y = np.array([0, 0, 1, 1])
    assert auc(y, np.array([0.1, 0.2, 0.8, 0.9])) == 1.0
    assert auc(y, np.array([0.5, 0.5, 0.5, 0.5])) == 0.5
    assert auc(y, np.array([0.1, 0.4, 0.35, 0.8])) == 0.75


def test_confusion_and_f1():
    y = np.array([1, 1, 0, 0])
    p = np.array([0.9, 0.2, 0.7, 0.1])
    assert confusion(y, p) == (1, 1, 1, 1)
    assert metrics(y, p)["f1"] == 0.5
