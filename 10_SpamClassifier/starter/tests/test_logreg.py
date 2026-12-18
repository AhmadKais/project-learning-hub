import numpy as np

from model.callbacks import Checkpoint, EarlyStopping, LossLogger
from model.logreg import LogRegClassifier
from tests.helpers import numeric_grad, toy


def test_gradient_check():
    X, y = toy()
    m = LogRegClassifier(lam=1e-3)
    m.w = np.random.default_rng(1).normal(0, 0.5, X.shape[1])
    m.b = 0.1
    m.backward(X, y)
    assert np.max(np.abs(m.dw - numeric_grad(m, X, y))) < 1e-6


def test_loss_goes_down_and_learns():
    X, y = toy()
    log = LossLogger()
    m = LogRegClassifier(lr=1.0, epochs=40).fit(X, y, X, y, [log])
    losses = [h["train_loss"] for h in log.history]
    assert losses[-1] < losses[0] * 0.6
    assert np.mean((m.predict_proba(X) >= 0.5) == y) > 0.9


def test_early_stopping_stops():
    X, y = toy()
    m = LogRegClassifier(epochs=200)
    stop = EarlyStopping(patience=3)
    stop.best = -1.0  # nothing can beat this, so it stops after 3 epochs
    log = LossLogger()
    m.fit(X, y, X, y, [stop, log])
    assert len(log.history) == 3


def test_checkpoint_restores_best():
    X, y = toy()
    m = LogRegClassifier(epochs=5)
    cp = Checkpoint()
    m.fit(X, y, X, y, [cp])
    assert np.allclose(m.w, cp.saved[0]) and cp.best_epoch >= 1


def test_round_trip():
    X, y = toy()
    m = LogRegClassifier(epochs=5).fit(X, y)
    m2 = LogRegClassifier.from_dict(m.to_dict())
    assert np.allclose(m.predict_proba(X), m2.predict_proba(X))
