import numpy as np
import pytest
import scipy.sparse as sp

from model.naive_bayes import NBClassifier


def toy():
    X = sp.csr_matrix(np.array([[3, 0, 1], [2, 0, 0], [0, 4, 1], [0, 2, 2]], dtype=float))
    return X, np.array([0, 0, 1, 1])


def test_laplace_by_hand():
    X, y = toy()
    m = NBClassifier(alpha=1.0).fit(X, y)
    # ham counts 5, 0, 1 (+1 each) -> 6/9, 1/9, 2/9
    assert np.allclose(np.exp(m.log_prob[0]), [6 / 9, 1 / 9, 2 / 9])
    assert np.allclose(np.exp(m.log_prior), [0.5, 0.5])


def test_same_as_sklearn():
    sklearn = pytest.importorskip("sklearn.naive_bayes")
    rng = np.random.default_rng(0)
    X = sp.csr_matrix(rng.poisson(0.3, (200, 50)).astype(float))
    y = (rng.random(200) < 0.3).astype(int)
    ours = NBClassifier(0.5).fit(X, y)
    theirs = sklearn.MultinomialNB(alpha=0.5).fit(X, y)
    assert np.max(np.abs(ours.log_prob - theirs.feature_log_prob_)) < 1e-9
    assert np.max(np.abs(ours.predict_proba(X) - theirs.predict_proba(X)[:, 1])) < 1e-9


def test_long_message_no_underflow():
    X, y = toy()
    m = NBClassifier().fit(X, y)
    p = m.predict_proba(sp.csr_matrix([[0, 3000, 0]]))
    assert p[0] > 0.99 and np.isfinite(p).all()


def test_weights_and_round_trip():
    X, y = toy()
    m = NBClassifier().fit(X, y)
    assert m.weights()[1] > 0 > m.weights()[0]  # word 1 is a spam word
    m2 = NBClassifier.from_dict(m.to_dict())
    assert np.allclose(m.predict_proba(X), m2.predict_proba(X))
