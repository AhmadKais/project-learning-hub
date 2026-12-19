import numpy as np
import pytest

from ml.callbacks import EarlyStopping, HistoryLogger
from ml.softmax import SoftmaxGD, features, softmax


def test_softmax_rows_sum_to_one_and_big_numbers_are_safe():
    p = softmax(np.array([[1.0, 2.0, 3.0], [1000.0, 0.0, -1000.0]]))
    assert np.allclose(p.sum(axis=1), 1) and not np.isnan(p).any()


def test_features():
    assert features([400, -200]).tolist() == [[1.0, 1.0], [-0.5, 0.5]]


def test_softmax_grad():
    rng = np.random.default_rng(0)
    Z, y = rng.normal(size=(30, 2)), rng.integers(0, 3, 30)
    net = SoftmaxGD()
    net.W, net.b = rng.normal(size=(2, 3)), rng.normal(size=3)
    dW, db = net.backward(Z, y)
    eps = 1e-5
    for i in range(2):
        for j in range(3):
            net.W[i, j] += eps
            up = net.loss(Z, y)
            net.W[i, j] -= 2 * eps
            down = net.loss(Z, y)
            net.W[i, j] += eps
            assert abs((up - down) / (2 * eps) - dW[i, j]) < 1e-6
    net.b[1] += eps
    up = net.loss(Z, y)
    net.b[1] -= 2 * eps
    assert abs((up - net.loss(Z, y)) / (2 * eps) - db[1]) < 1e-6


def test_fit_learns_and_logs():
    rng = np.random.default_rng(1)
    d = rng.normal(0, 200, 600)
    y = np.where(d + rng.normal(0, 100, 600) > 60, 0, np.where(d < -60, 2, 1))
    log = HistoryLogger()
    net = SoftmaxGD(lr=1.0).fit(features(d[:400]), y[:400], features(d[400:]), y[400:], 200, [log])
    assert log.rows[-1]["train_loss"] < log.rows[0]["train_loss"] < np.log(3) + 1e-9
    assert net.W[0, 0] > 0 > net.W[0, 2]           # a bigger gap -> more home wins, fewer away wins


def test_early_stopping_keeps_the_best_weights():
    stop = EarlyStopping(patience=2)
    net = SoftmaxGD()
    for epoch, loss in enumerate([0.9, 0.8, 0.85, 0.86], start=1):
        net.W[0, 0] = epoch
        stop.on_epoch_end(epoch, {"val_loss": loss}, net)
    assert stop.stop and stop.best_epoch == 2
    stop.restore(net)
    assert net.W[0, 0] == pytest.approx(2)
