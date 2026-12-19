"""The biggest eigenvalues of a symmetric matrix, one by one (power iteration + deflation)."""
import numpy as np


def top_eigen(G, k, tol=1e-10, max_iter=2000, seed=0):
    """Return (values, vectors) - vectors are the columns, biggest value first."""
    G = np.array(G, dtype=float)
    rng = np.random.default_rng(seed)
    values, vectors = [], []
    for _ in range(k):
        v = rng.normal(size=len(G))
        v /= np.linalg.norm(v)
        for _ in range(max_iter):
            w = G @ v
            size = np.linalg.norm(w)
            if size == 0:
                break
            w /= size
            done = np.abs(w - v).max() < tol
            v = w
            if done:
                break
        lam = v @ G @ v
        values.append(lam)
        vectors.append(v)
        G = G - lam * np.outer(v, v)
    return np.array(values), np.array(vectors).T
