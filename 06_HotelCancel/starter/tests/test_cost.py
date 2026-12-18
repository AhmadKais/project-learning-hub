import numpy as np

from ml.evaluator import best_threshold, cost


def test_cost_prices():
    y = np.array([1, 0])
    p = np.array([0.1, 0.9])  # one missed cancel, one false alarm
    assert cost(y, p, 0.5, room_price=100, compensation=300) == 400


def test_best_threshold_is_minimum():
    rng = np.random.default_rng(0)
    y = (rng.random(200) > 0.6).astype(int)
    p = np.clip(y * 0.4 + rng.random(200) * 0.6, 0, 1)
    t, table = best_threshold(y, p)
    assert min(c for _, c in table) == dict(table)[t]
