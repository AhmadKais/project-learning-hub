import numpy as np

from tests.helpers import check_gradients, toy
from ml.callbacks import EarlyStopping, HistoryLogger
from ml.models import MLP, LogisticGD, make_model
from ml.trainer import Trainer


def test_gradients_match():
    check_gradients(MLP(5, hidden=4, lam=0.01))


def test_mlp_learns():
    X, y = toy()
    m = Trainer(MLP(3, hidden=8), lr=0.2, epochs=30, batch=32).fit(X, y, X, y)
    assert ((m.predict_proba(X) >= 0.5) == y).mean() > 0.9


def test_early_stopping_and_history():
    X, y = toy()
    stop, hist = EarlyStopping(patience=2), HistoryLogger()
    Trainer(LogisticGD(3), lr=0.5, epochs=50, batch=32, callbacks=[stop, hist]).fit(X, y, X, y)
    assert len(hist.history) < 50
    assert hist.history[-1]["epoch"] - stop.best_epoch == 2


def test_make_model_and_params():
    assert make_model("logistic", 3).kind == "logistic"
    m = make_model("mlp", 3, hidden=4)
    m2 = MLP(3, hidden=4, seed=5)
    m2.set_params(m.get_params())
    X = np.ones((2, 3))
    assert np.allclose(m.predict_proba(X), m2.predict_proba(X))
