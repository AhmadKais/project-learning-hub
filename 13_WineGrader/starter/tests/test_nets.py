import numpy as np
import pytest

from ml.mlp import NeuralNetClassifier
from ml.netfit import class_weights, softmax, weighted_ce
from ml.softmax import SoftmaxClassifier


def test_softmax_rows():
    P = softmax(np.array([[2.6, 1.1, 0.3], [1000, 1000, 0]]))
    assert np.allclose(P.sum(axis=1), 1) and np.allclose(P[0], [0.756, 0.169, 0.076], atol=1e-3)
    assert np.allclose(P[1], [0.5, 0.5, 0])                # no overflow


def test_class_weights_and_loss():
    y = np.array([0, 0, 0, 1, 2, 2])
    cw = class_weights(y)
    assert np.allclose(cw, [6 / 9, 2.0, 1.0])
    P = np.full((6, 3), 1 / 3)
    assert weighted_ce(P, y, cw) == pytest.approx(np.log(3) * cw[y].mean())


def numeric_check(net, X, y, cw):
    grads = net.backward(net.forward(X), y, cw)
    worst = 0
    for p, g in zip(net.params(), grads):
        for idx in list(np.ndindex(p.shape))[:12]:
            old = p[idx]
            p[idx] = old + 1e-6
            up = net.loss(X, y, cw)
            p[idx] = old - 1e-6
            down = net.loss(X, y, cw)
            p[idx] = old
            worst = max(worst, abs((up - down) / 2e-6 - g[idx]))
    return worst


def test_gradient_softmax(wines, cfg):
    X, y = wines
    net = SoftmaxClassifier(cfg)
    net.start(12)
    net.W[...] = np.random.default_rng(0).normal(0, 0.5, net.W.shape)
    assert numeric_check(net, X[:30], y[:30], class_weights(y)) < 1e-6


def test_gradient_network(wines, cfg):
    X, y = wines
    net = NeuralNetClassifier(cfg, hidden=6)
    net.start(12)
    assert numeric_check(net, X[:30], y[:30], class_weights(y)) < 1e-6


def test_he_start(cfg):
    net = NeuralNetClassifier(cfg, hidden=500)
    net.start(12)
    assert net.W1.std() == pytest.approx(np.sqrt(2 / 12), rel=0.05)


def test_loss_goes_down_and_best_is_kept(wines, cfg):
    X, y = wines
    for net in (SoftmaxClassifier(cfg), NeuralNetClassifier(cfg, 16, 0.05, 0.2)):
        net.fit(X, y)
        h = net.history
        assert h[-1]["train_loss"] < h[0]["train_loss"]
        assert 1 <= net.best_epoch <= len(h)
        assert (net.predict(X) == y).mean() > 0.6


def test_dropout_only_in_training(cfg):
    net = NeuralNetClassifier(cfg, hidden=50, dropout=0.5)
    net.start(4)
    X = np.ones((3, 4))
    assert np.array_equal(net.forward(X), net.forward(X))
    net.forward(X, train=True)
    assert net.mask is not None and (net.mask == 0).any()
