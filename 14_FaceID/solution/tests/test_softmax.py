import numpy as np

from ml.nearest import NearestNeighbour
from ml.softmax import SoftmaxClassifier, softmax


def small_problem(seed=0):
    rng = np.random.default_rng(seed)
    Z = rng.normal(size=(60, 5))
    y = (Z[:, 0] > 0).astype(int) + (Z[:, 1] > 0).astype(int)
    return Z, y


def test_softmax_rows_sum_to_one_even_for_big_scores():
    p = softmax(np.array([[1000.0, 1001.0, 999.0], [1.0, 2.0, 3.0]]))
    assert np.allclose(p.sum(axis=1), 1) and not np.isnan(p).any()
    assert p[0].argmax() == 1


def test_gradient_check():
    Z, y = small_problem()
    m = SoftmaxClassifier(3, lam=0.01)
    m.start(5)
    m.W = np.random.default_rng(1).normal(0, 0.5, (5, 3))
    dW, db = m.backward(Z, y)
    eps = 1e-6
    for i, j in [(0, 0), (2, 1), (4, 2)]:
        m.W[i, j] += eps
        up = m.loss(Z, y)
        m.W[i, j] -= 2 * eps
        down = m.loss(Z, y)
        m.W[i, j] += eps
        assert abs((up - down) / (2 * eps) - dW[i, j]) < 1e-6
    m.b[1] += eps
    up = m.loss(Z, y)
    m.b[1] -= 2 * eps
    assert abs((up - m.loss(Z, y)) / (2 * eps) - db[1]) < 1e-6


def test_loss_goes_down():
    Z, y = small_problem()
    m = SoftmaxClassifier(3, lr=0.5)
    m.start(5)
    before = m.loss(Z, y)
    m.fit(Z, y, epochs=50)
    assert m.loss(Z, y) < before / 2
    assert (m.predict(Z) == y).mean() > 0.9


def test_weights_are_copied():
    m = SoftmaxClassifier(3)
    m.start(5)
    saved = m.get_weights()
    m.W += 1
    m.set_weights(saved)
    assert np.allclose(m.W, saved[0]) and m.W is not saved[0]


def test_nearest_neighbour_knows_its_training_points():
    Z, y = small_problem()
    nn = NearestNeighbour(3).fit(Z, y)
    assert (nn.predict(Z) == y).all()
    assert np.allclose(nn.predict_proba(Z[:4]).sum(axis=1), 1)
