import numpy as np

from model.metrics import auc, f1, precision_recall, report


def test_precision_recall_by_hand():
    y = np.array([1, 1, 1, 0, 0])
    p = np.array([0.9, 0.8, 0.2, 0.7, 0.1])
    pr, rc = precision_recall(y, p, 0.5)
    assert (pr, rc) == (2 / 3, 2 / 3)
    assert abs(f1(pr, rc) - 2 / 3) < 1e-12


def test_auc():
    y = np.array([0, 0, 1, 1])
    assert auc(y, np.array([0.1, 0.2, 0.8, 0.9])) == 1.0
    assert auc(y, np.array([0.5, 0.5, 0.5, 0.5])) == 0.5


def test_report_fp_per_1000():
    y = np.array([0] * 1000 + [1])
    p = np.array([0.9] * 5 + [0.0] * 995 + [0.9])
    assert report(y, p, 0.5)["fp_per_1000_ham"] == 5.0

