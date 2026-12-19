import numpy as np

from ml.power_iteration import top_eigen


def random_gram(n=30, seed=0):
    A = np.random.default_rng(seed).normal(size=(n, 200))
    return A @ A.T


def test_values_like_numpy_eigh():
    G = random_gram()
    ours, _ = top_eigen(G, 10)
    exact = np.linalg.eigh(G)[0][::-1][:10]
    assert np.abs(ours - exact).max() / exact[0] < 1e-6


def test_vectors_like_numpy_eigh_up_to_sign():
    G = random_gram(seed=1)
    _, ours = top_eigen(G, 5)
    exact = np.linalg.eigh(G)[1][:, ::-1][:, :5]
    for j in range(5):
        assert min(np.abs(ours[:, j] - exact[:, j]).max(), np.abs(ours[:, j] + exact[:, j]).max()) < 1e-5


def test_biggest_first_and_unit_length():
    values, vectors = top_eigen(random_gram(seed=2), 8)
    assert (np.diff(values) <= 1e-9).all()
    assert np.allclose(np.linalg.norm(vectors, axis=0), 1)


def test_zero_matrix_does_not_crash():
    values, _ = top_eigen(np.zeros((4, 4)), 2)
    assert np.allclose(values, 0)
