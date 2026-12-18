import numpy as np

from model.threshold import ThresholdSelector


def test_highest_recall_above_floor():
    y = np.array([1, 1, 1, 1, 0, 0, 0, 0])
    p = np.array([0.95, 0.9, 0.8, 0.6, 0.7, 0.3, 0.2, 0.1])
    t = ThresholdSelector(floor=0.98).choose(y, p)
    assert t["threshold"] == 0.71  # 0.70 would let the ham at 0.7 in
    assert t["precision_at_threshold"] == 1.0 and t["recall_at_threshold"] == 0.75


def test_never_below_half():
    y = np.array([1, 0])
    t = ThresholdSelector().choose(y, np.array([0.2, 0.1]))
    assert t["threshold"] >= 0.5


def test_floor_not_reached():
    y = np.array([1, 0, 1, 0])
    t = ThresholdSelector(floor=0.99).choose(y, np.array([0.9, 0.95, 0.6, 0.99]))
    assert "not reached" in t["rule"]
