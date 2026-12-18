import numpy as np

from phishguard.ml.evaluator import choose_threshold, pr_curve


def test_lowest_threshold_with_precision_floor():
    y = np.array([1, 1, 1, 0, 1, 0, 0, 0, 0, 0])
    p = np.array([0.95, 0.9, 0.85, 0.8, 0.6, 0.4, 0.3, 0.2, 0.1, 0.05])
    assert choose_threshold(y, p, 0.90) == 0.81  # at 0.80 the ham gets in: precision 0.75
    assert choose_threshold(y, p, 0.70) == 0.41


def test_pr_curve_has_101_points():
    y = np.array([1, 0, 1, 0])
    curve = pr_curve(y, np.array([0.9, 0.2, 0.6, 0.4]))
    assert len(curve) == 101 and curve[0][0] == 0.0 and curve[-1][0] == 1.0
