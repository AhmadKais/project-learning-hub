"""PCA with the Gram trick: eigenfaces from an N x N matrix instead of 4096 x 4096."""
import numpy as np

from ml.power_iteration import top_eigen


class PCA:
    def __init__(self, k, tol=1e-10, max_iter=2000):
        self.k = k
        self.tol = tol
        self.max_iter = max_iter

    def fit(self, X):
        self.mean = X.mean(axis=0)
        A = X - self.mean
        G = A @ A.T
        self.values, vecs = top_eigen(G, self.k, self.tol, self.max_iter)
        faces = A.T @ vecs
        self.faces = faces / np.linalg.norm(faces, axis=0)
        self.total = np.trace(G)
        self.scale = self.project(X).std(axis=0)
        return self

    def project(self, X):
        return (X - self.mean) @ self.faces

    def reconstruct(self, Z):
        return self.mean + Z @ self.faces.T

    def recon_error(self, X):
        """Mean squared distance between each photo and its rebuilt copy."""
        rebuilt = self.reconstruct(self.project(X))
        return ((X - rebuilt) ** 2).mean(axis=1)

    def coefficients(self, X):
        """The k numbers the classifier sees, each with std 1 on train."""
        return self.project(X) / self.scale

    def explained(self):
        """Share of the variance kept by the first 1, 2 ... k components."""
        return np.cumsum(self.values) / self.total
