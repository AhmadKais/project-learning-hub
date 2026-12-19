"""Weighted Minkowski distance. For ranking we keep the p-th power (no root): same order, less work."""
import numpy as np


def weighted_minkowski(a, b, w, p):
    return float(np.sum(w * np.abs(a - b) ** p) ** (1 / p))


def powered(a, B, w, p):
    """The p-th power of the distance from one wine a to every row of B."""
    return (w * np.abs(B - a) ** p).sum(axis=1)


def powered_matrix(A, B, w, p):
    """D[i, j] = the p-th power of the distance from A[i] to B[j], one feature at a time."""
    D = np.zeros((len(A), len(B)))
    for i in range(A.shape[1]):
        if w[i] != 0:
            D += w[i] * np.abs(A[:, i, None] - B[None, :, i]) ** p
    return D
