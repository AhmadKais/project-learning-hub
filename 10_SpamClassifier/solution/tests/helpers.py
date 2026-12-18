import numpy as np
import scipy.sparse as sp


def numeric_grad(model, X, y, eps=1e-6):
    """Change every weight a tiny bit and see how much the loss moves."""
    g = np.zeros_like(model.w)
    for j in range(len(model.w)):
        model.w[j] += eps
        up = model.loss(X, y)
        model.w[j] -= 2 * eps
        down = model.loss(X, y)
        model.w[j] += eps
        g[j] = (up - down) / (2 * eps)
    return g


def toy(n=200, d=8, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.random((n, d))
    y = (X[:, 0] + X[:, 1] - X[:, 2] > 0.5).astype(int)
    return sp.csr_matrix(X), y
