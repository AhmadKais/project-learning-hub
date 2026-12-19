"""PCA with the Gram trick: eigenfaces from an N x N matrix instead of 4096 x 4096."""
import numpy as np

from ml.power_iteration import top_eigen


class PCA:
    def __init__(self, k, tol=1e-10, max_iter=2000):
        self.k = k
        self.tol = tol
        self.max_iter = max_iter

    def fit(self, X):
        raise NotImplementedError("stage 2")

    def project(self, X):
        raise NotImplementedError("stage 2")

    def reconstruct(self, Z):
        raise NotImplementedError("stage 2")

    def recon_error(self, X):
        """Mean squared distance between each photo and its rebuilt copy."""
        raise NotImplementedError("stage 2")

    def coefficients(self, X):
        """The k numbers the classifier sees, each with std 1 on train."""
        raise NotImplementedError("stage 2")

    def explained(self):
        """Share of the variance kept by the first 1, 2 ... k components."""
        raise NotImplementedError("stage 2")
