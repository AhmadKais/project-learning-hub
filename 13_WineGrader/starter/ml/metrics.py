"""Weighted Minkowski distance. For ranking we keep the p-th power (no root): same order, less work."""
import numpy as np


def weighted_minkowski(a, b, w, p):
    raise NotImplementedError("stage 3")


def powered(a, B, w, p):
    """The p-th power of the distance from one wine a to every row of B."""
    raise NotImplementedError("stage 3")


def powered_matrix(A, B, w, p):
    """D[i, j] = the p-th power of the distance from A[i] to B[j], one feature at a time."""
    raise NotImplementedError("stage 3")
