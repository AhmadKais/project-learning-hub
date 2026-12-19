import numpy as np

import config
from ml.explainer import Explainer
from ml.fairness import age_band, by_group, gap, groups_of
from ml.metrics import auc
from ml.models import LogisticGD, SmallMLP
from ml.preprocess import Preprocessor
from ml.trainer import train
from tests.conftest import customer, make_customers
from tests.test_logistic import numeric_check


def test_gradients_network():
    rng = np.random.default_rng(1)
    X, y = rng.normal(size=(30, 4)), rng.integers(0, 2, 30)
    model = SmallMLP(4, hidden=5, lam=0.01, seed=3)
    model.b1 += 0.1                                   # keep the ReLUs away from exactly 0
    assert numeric_check(model, X, y) < 1e-5


def test_network_learns_what_a_line_cannot():
    """XOR: default when exactly one of two signs is on. Logistic stays near 0.5 AUC, the network does not."""
    rng = np.random.default_rng(2)
    X = rng.normal(size=(800, 2))
    y = ((X[:, 0] > 0) ^ (X[:, 1] > 0)).astype(int)
    log = train(LogisticGD(2), X[:600], y[:600], X[600:], y[600:], lr=1.0, epochs=200)
    net = train(SmallMLP(2, hidden=16, seed=0), X[:600], y[:600], X[600:], y[600:], lr=0.1, epochs=60, batch=32)
    assert auc(y[600:], log.predict_proba(X[600:])) < 0.65 < 0.9 < auc(y[600:], net.predict_proba(X[600:]))


def test_groups_and_by_group():
    X, y = make_customers(40)
    g = groups_of(X, config.FIELDS, config)
    assert set(g["sex"]) <= {"male", "female"} and age_band(29) == "21-29" and age_band(50) == "50+"
    y, p = np.array([1, 0, 1, 0]), np.array([0.9, 0.8, 0.2, 0.1])
    rows = by_group(y, p, np.array(["a", "a", "b", "b"]), 0.5)
    assert rows[0]["fpr"] == 1.0 and rows[1]["fnr"] == 1.0 and gap(rows, "fpr") == 1.0


def test_explainer_gives_three_reasons_in_words():
    X, y = make_customers(600)
    pre = Preprocessor(config, trend=True, sensitive=False).fit(X)
    Z = pre.transform(X)
    log = train(LogisticGD(Z.shape[1]), Z, y, Z, y, lr=1.0, epochs=200)
    reasons = Explainer(log, pre, config).reasons(customer(PAY_0=3, PAY_2=2))
    assert len(reasons) == 3 and "3 months late now" in reasons
    assert all("=" not in r for r in reasons)
