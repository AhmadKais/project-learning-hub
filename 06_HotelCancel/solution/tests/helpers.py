import numpy as np


def numeric_grad(model, X, y, name, eps=1e-6):
    p = getattr(model, name)
    g = np.zeros(p.shape)
    for i in np.ndindex(p.shape):
        old = p[i]
        p[i] = old + eps
        up = model.loss(X, y)
        p[i] = old - eps
        down = model.loss(X, y)
        p[i] = old
        g[i] = (up - down) / (2 * eps)
    return g


def check_gradients(model, seed=1):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(20, 5))
    y = (rng.random(20) > 0.5).astype(float)
    model.backward(X, y)
    for name in model.params:
        a = model.grads[name]
        n = numeric_grad(model, X, y, name)
        assert np.linalg.norm(a - n) / (np.linalg.norm(a) + np.linalg.norm(n)) < 1e-5, name


def toy(n=400):
    rng = np.random.default_rng(0)
    X = rng.normal(size=(n, 3))
    y = (X[:, 0] + 0.5 * X[:, 1] > 0).astype(float)
    return X, y
