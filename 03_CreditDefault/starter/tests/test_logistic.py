import numpy as np
import pytest

import config
from ml.metrics import auc
from ml.models import EveryonePays, LogisticGD, sigmoid
from ml.preprocess import Preprocessor
from ml.trainer import train
from tests.conftest import make_customers


def numeric_check(model, X, y, eps=1e-6):
    """The biggest relative gap between backward and (L(w + eps) - L(w - eps)) / 2 eps."""
    model.backward(X, y)
    worst = 0.0
    for name in model.params:
        values = getattr(model, name).reshape(-1)       # a view: changing it changes the model
        for i in range(min(values.size, 12)):
            old = values[i]
            values[i] = old + eps
            up = model.loss(X, y)
            values[i] = old - eps
            down = model.loss(X, y)
            values[i] = old
            numeric = (up - down) / (2 * eps)
            analytic = model.grads[name].reshape(-1)[i]
            worst = max(worst, abs(numeric - analytic) / max(1e-8, abs(numeric) + abs(analytic)))
    return worst


def test_sigmoid():
    assert sigmoid(np.array([0.0]))[0] == 0.5
    assert sigmoid(np.array([1000.0, -1000.0])).tolist() == pytest.approx([1, 0], abs=1e-12)


def test_auc_by_hand():
    assert auc([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) == 0.75
    assert auc([0, 1, 0, 1], [0.5, 0.5, 0.5, 0.5]) == 0.5        # ties count half
    assert auc([1, 1, 0], [0.9, 0.8, 0.1]) == 1.0


def test_gradients_logistic():
    rng = np.random.default_rng(0)
    X, y = rng.normal(size=(40, 5)), rng.integers(0, 2, 40)
    model = LogisticGD(5, lam=0.01)
    model.w, model.b = rng.normal(size=5), np.array(0.3)
    assert numeric_check(model, X, y) < 1e-5
    model.pos_weight = 3.5                       # with class weights too
    assert numeric_check(model, X, y) < 1e-5


def test_training_learns():
    X, y = make_customers(600)
    Z = Preprocessor(config).fit(X).transform(X)
    model = LogisticGD(Z.shape[1])
    start = model.loss(Z, y)
    train(model, Z[:400], y[:400], Z[400:], y[400:], lr=1.0, epochs=200)
    assert model.loss(Z, y) < start and auc(y[400:], model.predict_proba(Z[400:])) > 0.8


def test_sklearn_match():
    """Our logistic regression and scikit-learn's: test AUC within 0.01."""
    sklearn = pytest.importorskip("sklearn.linear_model")
    X, y = make_customers(800)
    Z = Preprocessor(config).fit(X[:600]).transform(X)
    ours = train(LogisticGD(Z.shape[1]), Z[:600], y[:600], Z[600:], y[600:], lr=1.0, epochs=1500)
    theirs = sklearn.LogisticRegression(max_iter=5000).fit(Z[:600], y[:600])
    assert abs(auc(y[600:], ours.predict_proba(Z[600:])) - auc(y[600:], theirs.predict_proba(Z[600:])[:, 1])) < 0.01


def test_everyone_pays():
    p = EveryonePays(0.22).predict_proba(np.zeros((3, 2)))
    assert p.tolist() == [0.22] * 3 and auc([0, 1, 0], p) == 0.5
