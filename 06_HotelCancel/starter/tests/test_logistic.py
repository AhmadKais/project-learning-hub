import numpy as np

from tests.helpers import check_gradients, toy
from ml.models import LogisticGD, sigmoid
from ml.trainer import Trainer


def test_sigmoid():
    assert sigmoid(np.array(0.0)) == 0.5
    assert sigmoid(np.array(-1000.0)) >= 0


def test_gradients_match():
    m = LogisticGD(5, lam=0.01)
    m.w = np.random.default_rng(2).normal(size=5)
    check_gradients(m)


def test_logistic_learns():
    X, y = toy()
    m = Trainer(LogisticGD(3), lr=0.5, epochs=20, batch=32).fit(X, y, X, y)
    assert ((m.predict_proba(X) >= 0.5) == y).mean() > 0.95


def test_params_round_trip():
    m = LogisticGD(3)
    m.w = np.array([1.0, 2.0, 3.0])
    m2 = LogisticGD(3)
    m2.set_params(m.get_params())
    assert np.allclose(m2.w, [1, 2, 3])
