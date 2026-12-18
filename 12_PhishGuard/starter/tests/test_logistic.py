import numpy as np
from sklearn.linear_model import LogisticRegression as SkLogistic

from phishguard.ml.logistic import LogisticRegression, sigmoid


def numeric_grad(m, X, y, eps=1e-6):
    g = np.zeros_like(m.w)
    for j in range(len(m.w)):
        m.w[j] += eps
        up = m.loss(X, y)
        m.w[j] -= 2 * eps
        down = m.loss(X, y)
        m.w[j] += eps
        g[j] = (up - down) / (2 * eps)
    return g


def test_sigmoid():
    assert sigmoid(0) == 0.5 and sigmoid(1000) > 0.999999 and 0 < sigmoid(-1000) < 1e-6  # no overflow


def test_gradient_check(toy):
    X, y = toy
    m = LogisticRegression(reg=0.01)
    m.start(4)
    m.w = np.array([0.3, -0.2, 0.5, 0.1])
    dw, db = m.gradients(X, y)
    num = numeric_grad(m, X, y)
    assert np.max(np.abs(dw - num) / (np.abs(dw) + np.abs(num))) < 1e-5


def test_loss_goes_down(toy):
    X, y = toy
    m = LogisticRegression(lr=0.1)
    m.start(4)
    before = m.loss(X, y)
    for _ in range(20):
        m.train_epoch(X, y)
    assert m.loss(X, y) < before / 2


def test_same_accuracy_as_sklearn(toy):
    X, y = toy
    ours = LogisticRegression(lr=0.1, reg=0.0).fit(X, y, epochs=100)
    theirs = SkLogistic().fit(X, y)
    a = np.mean((ours.predict_proba(X) >= 0.5) == y)
    b = np.mean(theirs.predict(X) == y)
    assert abs(a - b) < 0.01


def test_round_trip(toy):
    X, y = toy
    m = LogisticRegression().fit(X, y, epochs=5)
    m2 = LogisticRegression.from_dict(m.to_dict())
    assert np.allclose(m.predict_proba(X), m2.predict_proba(X))
