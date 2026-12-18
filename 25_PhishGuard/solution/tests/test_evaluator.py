import numpy as np

from phishguard.ml.evaluator import auc, metrics


def test_metrics_by_hand():
    y = np.array([1, 1, 1, 0, 0])
    p = np.array([0.9, 0.8, 0.3, 0.7, 0.1])
    m = metrics(y, p, 0.5)
    assert (m["tp"], m["fp"], m["fn"], m["tn"]) == (2, 1, 1, 1)
    assert abs(m["precision"] - 2 / 3) < 1e-12 and abs(m["f1"] - 2 / 3) < 1e-12


def test_auc():
    y = np.array([0, 0, 1, 1])
    assert auc(y, np.array([0.1, 0.4, 0.35, 0.8])) == 0.75

